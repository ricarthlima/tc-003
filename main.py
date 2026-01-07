# main.py
import sys
import time
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.prompt import Prompt
from rich.rule import Rule
from rich.live import Live
from langchain_core.messages import HumanMessage
from app.graph import graph

# Configuração visual
console = Console()

def print_header():
    console.clear()
    console.print(Rule(style="white"))
    console.print("[bold white]SADC - SISTEMA DE APOIO À DECISÃO CLÍNICA[/bold white]", justify="center")
    console.print("[dim]v1.0.3 | Ambiente de Homologação | Tech Challenge Fase 3[/dim]", justify="center")
    console.print(Rule(style="white"))
    console.print("\n")

def typewriter_effect(text: str, title: str, border_style: str):
    """
    Simula o efeito de digitação dentro de um Painel Rich.
    """
    accumulated_text = ""
    
    # O Live permite atualizar o componente na tela sem pular linha
    with Live(console=console, refresh_per_second=15) as live:
        for char in text:
            accumulated_text += char
            
            # Cria o painel com o texto acumulado até agora
            panel = Panel(
                Markdown(accumulated_text),
                title=title,
                title_align="left",
                border_style=border_style,
                padding=(1, 2)
            )
            
            # Atualiza a tela
            live.update(panel)
            
            # Pequeno delay para efeito de digitação (ajuste conforme gosto)
            time.sleep(0.005) 

def run_chat_interface():
    print_header()
    
    while True:
        user_input = Prompt.ask("[bold blue]Médico/Solicitante[/bold blue]")
        
        if user_input.lower() in ['sair', 'q', 'exit', 'quit']:
            console.print("\n[dim]Encerrando sessão segura...[/dim]")
            break
        
        if not user_input:
            continue

        final_response = ""
        safety_issue = False
        patient_id = None

        # Fase 1: Processamento (Spinner)
        try:
            with console.status("[dim]Processando requisição...[/dim]", spinner="simpleDots"):
                # Execução do fluxo
                initial_state = {"messages": [HumanMessage(content=user_input)]}
                result = graph.invoke(initial_state)
                
                final_response = result.get("final_response", "")
                safety_issue = result.get("safety_error", False)
                patient_id = result.get("patient_id")
                
        except Exception as e:
            console.print(f"[bold red]ERRO DE SISTEMA:[/bold red] {e}")
            continue

        # Feedback de Log discreto (aparece antes da resposta)
        if patient_id:
            console.print(f"[dim]>> Acesso à base de dados: ID {patient_id}[/dim]")

        # Fase 2: Renderização (Animação de Stream)
        console.print("\n[bold]RESPOSTA DO SISTEMA:[/bold]")
        
        # Definição de estilos
        border_style = "red" if safety_issue else "white"
        title = "ALERTA DE CONFORMIDADE" if safety_issue else "Parecer Técnico"
        
        # Chama a função de animação em vez de printar direto
        typewriter_effect(final_response, title, border_style)
        
        console.print("\n")

if __name__ == "__main__":
    try:
        run_chat_interface()
    except KeyboardInterrupt:
        console.print("\n[bold]Sessão interrompida pelo usuário.[/bold]")