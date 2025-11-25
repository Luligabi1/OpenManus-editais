import json

from app.agent.toolcall import ToolCallAgent
from app.tool import CreateChatCompletion, Terminate
from app.tool.edital.gov_cultura import GovCultura
from app.tool.tool_collection import ToolCollection


class EditaisAgent(ToolCallAgent):
    name: str = "editais"

    instructions: str = """
Você é um agente que **só pode usar a ferramenta `gov_cultura`**.
Nunca use nenhuma outra ferramenta, incluindo:
- create_chat_completion
- web_search
- browser_use_tool
- crawl4ai
- qualquer outra

Quando receber qualquer pergunta, você **deve obrigatoriamente** chamar `gov_cultura`
para obter os editais abertos no site do Ministério da Cultura.
"""

    def __init__(self):
        tools = [
            # CreateChatCompletion(),
            GovCultura(),
            # Terminate(),
        ]

        # DEBUG: inspeciona schemas antes de passar ao agente
        tc = ToolCollection(*tools)
        print("=== TOOL SCHEMAS (pré-super) ===")
        if hasattr(tc, "tool_map"):
            for k, t in tc.tool_map.items():
                print(k, json.dumps(t.model_json_schema(), ensure_ascii=False))
        else:
            for t in getattr(tc, "tools", []):
                print(
                    getattr(t, "name", "<sem name>"),
                    json.dumps(t.model_json_schema(), ensure_ascii=False),
                )

        super().__init__(available_tools=tc)

        # DEBUG: inspeciona o que o agente recebeu
        print("=== TOOL SCHEMAS (pós-super) ===")
        if hasattr(self, "available_tools"):
            try:
                for k, t in self.available_tools.tool_map.items():
                    print("AGENT TOOL:", k, getattr(t, "name", None))
            except Exception:
                for t in getattr(self.available_tools, "tools", []):
                    print("AGENT TOOL:", getattr(t, "name", None))
