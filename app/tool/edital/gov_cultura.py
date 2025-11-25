import json
from typing import Any, Dict, Optional

import requests
from bs4 import BeautifulSoup

from app.tool.base import BaseTool, ToolResult


class GovCultura(BaseTool):
    name: str = "gov_cultura"
    description: str = "Busca por editais abertos no site do Ministério da Cultura"
    parameters: Dict[str, Any] = {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "Termo de busca opcional para filtrar os editais",
            }
        },
        "required": [],
    }

    async def execute(self, **kwargs) -> ToolResult:
        """
        Busca por editais abertos no site do Ministério da Cultura.

        Args:
            query (str, optional): Termo de busca para filtrar os editais.

        Returns:
            ToolResult: Objeto contendo os resultados da busca por editais
        """
        try:
            query = kwargs.get("query", "")
            url = "https://www.gov.br/cultura/pt-br/assuntos/editais/inscricoes-abertas"
            r = requests.get(url, timeout=20)
            r.raise_for_status()

            soup = BeautifulSoup(r.text, "html.parser")
            resultados = []
            status_validos = [
                "Aberto",
                "Em breve",
                "Inscrições",
                "Previsto",
                "Aberta",
                "Em andamento",
            ]

            for item in soup.select(".listing-item"):
                titulo = item.select_one(".title")
                status = item.select_one(".state")
                link = item.select_one("a")

                if not (titulo and status and link):
                    continue

                titulo_texto = titulo.get_text(strip=True)
                estado = status.get_text(strip=True)

                # Filtra por status e por query, se fornecida
                if any(s.lower() in estado.lower() for s in status_validos) and (
                    not query or query.lower() in titulo_texto.lower()
                ):

                    edital_url = link["href"]
                    resultados.append(
                        {
                            "titulo": titulo_texto,
                            "status": estado,
                            "url": edital_url,
                        }
                    )

            return ToolResult(output={"editais": resultados})

        except requests.RequestException as e:
            return ToolResult(error=f"Erro na requisição HTTP: {str(e)}")
        except Exception as e:
            return ToolResult(error=f"Erro inesperado ao buscar editais: {str(e)}")

    def __call__(self, **kwargs) -> ToolResult:
        """Permite que a ferramenta seja chamada como uma função."""
        return self.execute(**kwargs)
