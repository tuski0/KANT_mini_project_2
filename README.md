# 채용 서류 심사 실습

프로젝트 루트에서 `uv sync`로 환경을 준비한다. 아래 명령은 모두 프로젝트 루트에서 실행한다. 기존 `src.*` 실행 경로는 패키지와 `scripts`로 옮겼다.

## 전체 심사 실행

Langfuse에 `tech_reader`, `hr_reader`, `hiring_chair` 프롬프트를 등록하고 로컬 환경에 `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`, `LANGFUSE_BASE_URL`, `OPENAI_API_KEY`를 설정한다.

첫 번째 터미널에서 연봉 MCP 서버를 실행한다. 서버는 `127.0.0.1:8001`에서 요청을 받는다.

```sh
uv run python -m kant_mini_project_2.infrastructure.salary.server
```

두 번째 터미널에서 심사를 시작하고 지원 직무를 입력한다. 샘플 이력서 `resume_test.pdf`의 내용이 모델에 전달된다.

```sh
uv run python -m kant_mini_project_2
```

## Notion에 심사 카드 발행

기본 명령은 터미널에만 출력한다. 채용 대시보드에도 저장하려면 위의 두 번째 명령 대신 다음 명령을 쓴다.

```sh
uv run python -m kant_mini_project_2 --publish-notion
```

- `.env`에 `NOTION_MCP_URL=https://mcp.notion.com/mcp`와 `NOTION_PARENT_PAGE_ID`를 설정한다. 상위 페이지의 접근 권한을 확인한다.
- 합의하거나 재심을 두 번 마치면 발행한다. 최종 판정이 없으면 카드에 미정으로 표시한다.
- 브라우저에서 OAuth 인증을 완료하면 생성된 페이지 주소가 터미널에 표시된다.
- 같은 상태에 `notion_url`이 있으면 다시 발행하지 않는다. CLI를 새로 실행하면 별도 심사로 처리하므로 오류 후 재시도 전에 대시보드를 확인한다.

## 개별 실습과 테스트

| 명령 | 실행 내용 |
| --- | --- |
| `uv run python -m scripts.load_resume` | 샘플 PDF 원문 출력 |
| `uv run python -m scripts.extract_resume` | OpenAI 모델로 이력서 정보 추출 |
| `uv run python -m scripts.preview_notion` | 샘플 심사 문서를 터미널에서 미리보기 |
| `uv run python -m unittest discover -s tests -v` | 외부 API 없이 자동 테스트 |

## 코드 위치

패키지 경로는 `src/kant_mini_project_2/`다.

| 위치 | 역할 |
| --- | --- |
| `__main__.py`, `cli.py` | 패키지 실행, 터미널 입력과 출력 |
| `domain/screening.py`, `domain/salary.py` | 이력서와 위원장 응답 스키마, 판정 종류, 경력별 연봉 기준 |
| `application/state.py`, `application/graph.py` | 심사 상태와 실무·HR·위원장 노드, 재심 분기 |
| `application/resume.py` | 서류 추출과 연봉 조회 순서 |
| `infrastructure/resume.py`, `infrastructure/reviews.py` | PDF 읽기, OpenAI와 Langfuse 호출 |
| `infrastructure/salary/client.py`, `infrastructure/salary/server.py` | 연봉 MCP 호출과 서버 실행 |
| `infrastructure/notion/publisher.py` | 심사 문서 생성 |

STEP 04-3~04-4에서는 `uv run python -m kant_mini_project_2.infrastructure.notion.client`로 OAuth 인증 후 도구 목록을 조회한다. 이 명령은 Notion 페이지를 생성하거나 수정하지 않는다.
