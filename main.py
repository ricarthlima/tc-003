# main.py
import sys
import time
from langchain_core.messages import HumanMessage
from app.graph import graph

def type_effect(text, delay=0.01):
    """Efeito visual de digitação para ficar mais fluido no terminal"""
    for char in text:
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(delay)
    print()

def run_chat_interface():
    print("\n" + "="*60)
    print("🏥  MEDICAL ASSISTANT AI - AMBIENTE DE TESTE  🏥")
    print("="*60)
    print("Digite sua dúvida médica ou consulte um paciente (Ex: 'O paciente 123...')")
    print("Digite 'sair' ou 'q' para encerrar o sistema.")
    print("-" * 60 + "\n")

    while True:
        try:
            # Input interativo do usuário
            user_input = input("👤 MÉDICO/USUÁRIO > ").strip()
            
            # Condição de saída
            if user_input.lower() in ['sair', 'q', 'exit']:
                print("\nEncerrando sistema... Até logo!")
                break
            
            if not user_input:
                continue

            print("\n⏳ Processando... (Consultando protocolos e base de dados)\n")
            
            # Prepara o estado e invoca o grafo
            initial_state = {"messages": [HumanMessage(content=user_input)]}
            result = graph.invoke(initial_state)
            
            # Extrai resultados
            response = result.get("final_response")
            safety_issue = result.get("safety_error")
            
            # Exibe a resposta com formatação
            print("🤖 ASSISTENTE:")
            type_effect(response) # Efeito bonitinho de digitação
            
            if safety_issue:
                print("\n[🛡️  GUARDRAIL: Resposta contém conteúdo sensível monitorado]")
            
            print("\n" + "-"*60 + "\n")

        except KeyboardInterrupt:
            print("\nEncerrando sistema...")
            break
        except Exception as e:
            print(f"\n❌ Ocorreu um erro inesperado: {e}\n")

if __name__ == "__main__":
    run_chat_interface()