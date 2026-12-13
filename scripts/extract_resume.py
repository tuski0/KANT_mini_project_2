import json

from dotenv import load_dotenv

from kant_mini_project_2.infrastructure.resume import read_resume_facts

if __name__ == "__main__":
    load_dotenv()
    facts = read_resume_facts("resume_test.pdf")
    print(json.dumps(facts, ensure_ascii=False, indent=4))
