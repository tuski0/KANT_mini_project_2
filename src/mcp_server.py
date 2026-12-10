from fastmcp import FastMCP

# "HRStreamServer"라는 이름의 FastMCP 서버 인스턴스 생성
mcp = FastMCP("HRStreamServer")

# Tools ( 실행형 도구 )
@mcp.tool()
def check_salary(years_of_exp : int, expected_salary : int ) -> dict:
    """
    지원자의 연차와 희망 연봉을 입력받아 사내 직급별 표준 연봉 밴드와의 초과/부합 여부를 판별하는 도구
    """
    
    if 0 <= years_of_exp <= 2:
        minimum, maximum = 3000, 4000
    elif 3 <= years_of_exp <= 5:
        minimum, maximum = 4000, 5500
    elif 6 <= years_of_exp <= 9:
        minimum, maximum = 5500, 9000
    else :
        return {"status" : "확인 필요"}
    
    
    if minimum <= expected_salary <= maximum :
        return  {"status" : "부합" , "minimum" : minimum, "maximum" : maximum}
    elif expected_salary < minimum :
        return {"status" : "하한 미달", "minimum" : minimum, "maximum" : maximum}
    else :
        return  {"status" : "초과" , "minimum" : minimum, "maximum" : maximum}
    
# 서버 프로세스 실행 ( Streamable HTTP 모드 )
if __name__ == "__main__" :
    mcp.run(transport="streamable-http", host="127.0.0.1", port=8001) 
    # FastAPI가 8000 포트 사용으로 8001포트 사용
    