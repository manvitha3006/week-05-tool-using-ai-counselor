"""Run the Week 05 Tool-Using AI Counselor demo."""
from agent import answer_question
from pipeline import plain_python_pipeline, langchain_pipeline

def main():
    print("CAMPUS AI COUNSELOR")
    print("Try: 'What is the duration of Machine Learning?'")
    print("Try: 'What are the prerequisites for Deep Learning?'")
    question = input("\nYour question: ")
    result = answer_question(question)
    print("\nCounselor:", result["answer"])
    print("Tool calls:", len(result["tool_calls"]))
    print("\nPipeline comparison:")
    print("Plain Python:", plain_python_pipeline(question))
    try:
        print("LangChain:", langchain_pipeline(question))
    except RuntimeError as exc:
        print("LangChain:", exc)

if __name__ == "__main__":
    main()
