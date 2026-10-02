import os
from groq import Groq
from dotenv import load_dotenv

# Charger la clé API depuis le fichier .env
load_dotenv()

# Créer le client Groq
client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

print("🤖 Assistant Groq")
print("Écris 'quitter' pour fermer le programme.\n")

while True:
    question = input("Vous : ")

    if question.lower() == "quitter":
        print("Assistant : Au revoir Isra 👋")
        break

    reponse = client.chat.completions.create(
        model="model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "system",
                "content": "Tu es un assistant intelligent qui répond clairement en français."
            },
            {
                "role": "user",
                "content": question
            }
        ],
        temperature=0.2
    )
    
    print("\nAssistant :", reponse.choices[0].message.content)
    print()
