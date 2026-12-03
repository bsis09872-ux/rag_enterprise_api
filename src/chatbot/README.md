# README | Purpose and Composition of each file
## chatbot ([실습 1] 사내 규정 챗봇)
사내 규정 문서를 청킹 → 증분 인덱싱 → 부서 필터 검색 → 인용 포함 답변까지 처리한다. 컬렉션: `CHATBOT_COLLECTION`

1. schemas.py : `PolicyMetadata`(메타데이터 표준), 요청 DTO 3개, `CitedAnswerOutput`(Structured Output)
2. chunker.py : 문서 로드(txt/pdf), 청크 크기 비교 미리보기, 분할 + 메타데이터·SHA-256 해시 부여
3. indexer.py : 기존 해시 조회 후 신규 청크만 PGVector에 적재 (증분 인덱싱)
4. retriever.py : 부서 Pre-filtering + `similarity_score_threshold` 검색
5. generator.py : 번호 붙인 문맥으로 답변 생성, 인용 번호 → 출처 역매핑
6. router.py : `/v1/chatbot` 엔드포인트 3개 (`/chunks/preview`, `/documents/index`, `/ask`)

## Import
### chunker.py
| import | 역할 |
|---|---|
| `hashlib` | 청크 내용의 SHA-256 해시 (`content_hash`) |
| `pathlib.Path` | 파일 존재 확인, 확장자 판별 |
| `langchain_community.document_loaders.PyPDFLoader, TextLoader` | pdf / txt 문서 로드 |
| `langchain_core.documents.Document` | 청크 단위 (본문 + 메타데이터) |
| `langchain_text_splitters.RecursiveCharacterTextSplitter` | 문단 → 문장 → 단어 순으로 자르는 분할기 |
| `shared.core.exceptions.NotFoundException` | 문서 파일이 없을 때 404 |
| `shared.core.logger.get_logger` | 로거 |
| `chatbot.schemas.PolicyMetadata` | 청크 메타데이터 검증 |

### indexer.py
| import | 역할 |
|---|---|
| `shared.core.config.settings` | 컬렉션 이름 |
| `shared.core.logger.get_logger` | 적재 결과 로그 |
| `shared.core.vector_store.get_raw_db_connection` | 기존 `content_hash` raw SQL 조회 |
| `shared.core.vector_store.get_vector_store` | 신규 청크 `add_documents` |
| `chatbot.chunker.split_and_enrich` | 분할 + 메타데이터 부여 결과 받기 |

### retriever.py
| import | 역할 |
|---|---|
| `langchain_core.documents.Document` | 반환 타입 |
| `shared.core.config.settings` | 컬렉션 이름 |
| `shared.core.logger.get_logger` | 검색 결과 건수 로그 |
| `shared.core.vector_store.get_vector_store` | `as_retriever`로 검색기 생성 |

### generator.py
| import | 역할 |
|---|---|
| `langchain_core.documents.Document` | 검색된 청크 타입 |
| `langchain_core.prompts.ChatPromptTemplate` | system / human 프롬프트 템플릿 |
| `shared.core.logger.get_logger` | 로거 |
| `shared.core.vector_store.get_llm` | 답변 생성 LLM |
| `chatbot.retriever.retrieve_policy_chunks` | 근거 청크 검색 |
| `chatbot.schemas.CitedAnswerOutput` | `with_structured_output` 스키마 |

### router.py
| import | 역할 |
|---|---|
| `fastapi.APIRouter` | `/v1/chatbot` 라우터 |
| `shared.core.schemas.APIResponse` | 응답 형식 |
| `chatbot.chunker.preview_chunking` | `/chunks/preview` |
| `chatbot.indexer.index_policy_document` | `/documents/index` |
| `chatbot.generator.ask_policy_chatbot` | `/ask` |
| `chatbot.schemas.*Request` | 요청 DTO |
