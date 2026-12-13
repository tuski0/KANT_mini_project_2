async def screen_resume(pdf_path: str, *, read_facts, check_salary) -> dict:
    """경력과 희망 연봉이 모두 있을 때만 연봉 조회를 요청한다."""
    facts = read_facts(pdf_path)
    years = facts["years_of_exp"]
    salary = facts["expected_salary"]
    if years is None or salary is None:
        salary_check = {"status": "확인 필요"}
    else:
        salary_check = await check_salary(years, salary)
    return {**facts, "salary_check": salary_check}
