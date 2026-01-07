# main.py
import sys
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.prompt import Prompt
from rich.rule import Rule
from langchain_core.messages import HumanMessage
from app.graph import graph

# Configuração visual sóbria
console = Console()

def print_header():
    console.clear()
    # Cabeçalho corporativo
    console.print(Rule(style="white"))
    console.print("[bold white]SADC - SISTEMA DE APOIO À DECISÃO CLÍNICA[/bold white]", justify="center")
    console.print("[dim]v1.0.2 | Ambiente de Homologação | Tech Challenge Fase 3[/dim]", justify="center")
    console.print(Rule(style="white"))
    console.print("\n")

def run_chat_interface():
    print_header()
    
    while True:
        # Prompt minimalista
        user_input = Prompt.ask("[bold blue]Médico/Solicitante[/bold blue]")
        
        # Comandos de saída
        if user_input.lower() in ['sair', 'q', 'exit', 'quit']:
            console.print("\n[dim]Encerrando sessão segura...[/dim]")
            break
        
        if not user_input:
            continue

        # Status discreto (sem animações exageradas)
        try:
            with console.status("[dim]Processando requisição...[/dim]", spinner="simpleDots"):
                
                # Execução do fluxo
                initial_state = {"messages": [HumanMessage(content=user_input)]}
                result = graph.invoke(initial_state)
                
                final_response = result.get("final_response", "")
                safety_issue = result.get("safety_error", False)
                
                # Feedback de acesso a dados (Log discreto)
                if result.get("patient_id"):
                    console.print(f"[dim]>> Acesso à base de dados: ID {result['patient_id']}[/dim]")

        except Exception as e:
            console.print(f"[bold red]ERRO DE SISTEMA:[/bold red] {e}")
            continue

        # Renderização da Resposta
        console.print("\n[bold]RESPOSTA DO SISTEMA:[/bold]")
        
        # Definição de estilos baseados na severidade
        border_style = "red" if safety_issue else "white"
        title = "ALERTA DE CONFORMIDADE" if safety_issue else "Parecer Técnico"
        
        # Painel formal
        console.print(Panel(
            Markdown(final_response),
            title=title,
            title_align="left",
            border_style=border_style,
            padding=(1, 2)
        ))
        
        console.print("\n")

if __name__ == "__main__":
    try:
        run_chat_interface()
    except KeyboardInterrupt:
        console.print("\n[bold]Sessão interrompida pelo usuário.[/bold]")