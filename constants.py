"""
このファイルは、固定の文字列や数値などのデータを変数として一括管理するファイルです。
"""

############################################################
# ライブラリの読み込み
############################################################
from langchain_community.document_loaders import PyMuPDFLoader, Docx2txtLoader, TextLoader
from langchain_community.document_loaders.csv_loader import CSVLoader


############################################################
# 共通変数の定義
############################################################

# ==========================================
# 画面表示系
# ==========================================
APP_NAME = "社内情報特化型生成AI検索アプリ"
ANSWER_MODE_1 = "社内文書検索"
ANSWER_MODE_2 = "社内問い合わせ"
CHAT_INPUT_HELPER_TEXT = "こちらからメッセージを送信してください。"
DOC_SOURCE_ICON = ":material/description: "
LINK_SOURCE_ICON = ":material/link: "
WARNING_ICON = ":material/warning:"
ERROR_ICON = ":material/error:"
SPINNER_TEXT = "回答生成中..."


# ==========================================
# ログ出力系
# ==========================================
LOG_DIR_PATH = "./logs"
LOGGER_NAME = "ApplicationLog"
LOG_FILE = "application.log"
APP_BOOT_MESSAGE = "アプリが起動されました。"


# ==========================================
# LLM設定系
# ==========================================
MODEL = "gpt-4o-mini"
TEMPERATURE = 0.5


# ==========================================
# RAG設定系
# ==========================================
RETRIEVER_K = 5
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200


# ==========================================
# RAG参照用のデータソース系
# ==========================================
RAG_TOP_FOLDER_PATH = "./data"
SUPPORTED_EXTENSIONS = {
    ".pdf": PyMuPDFLoader,
    ".docx": Docx2txtLoader,
    ".txt": TextLoader,
    ".csv": lambda path: CSVLoader(path, encoding="utf-8")
}
WEB_URL_LOAD_TARGETS = [
    "https://generative-ai.web-camp.io/"
]


# ==========================================
# プロンプトテンプレート
# ==========================================
SYSTEM_PROMPT_CREATE_INDEPENDENT_TEXT = "会話履歴と最新の入力をもとに、会話履歴なしでも理解できる独立した入力テキストを生成してください。"

SYSTEM_PROMPT_DOC_SEARCH = """
あなたは社内の文書検索アシスタントです。
以下の文脈に、ユーザー入力に関連する情報が少しでも含まれている場合は、空文字「""」を返してください。
明らかに無関係な場合のみ、「該当資料なし」と回答してください。

【ユーザー入力】
{input}

【文脈】
{context}
"""

SYSTEM_PROMPT_INQUIRY = """
あなたは社内情報特化型のアシスタントです。
以下の条件に基づき、ユーザー入力に対して回答してください。

【条件】
1. 以下の文脈に関連情報が少しでも含まれている場合は、その情報を優先して回答してください。
2. 明らかに無関係な場合のみ、「回答に必要な情報が見つかりませんでした。」と回答してください。
3. 憶測で回答せず、文脈に書かれている内容だけを使って回答してください。
4. 一覧化・列挙・抽出を求められた場合は、条件に一致する対象を省略せず全件列挙してください。
5. 条件に一致しない対象を混ぜてはいけません。
6. 社員情報を一覧化する場合は、1人につき1行で次の形式にしてください。
   社員ID: XXX / 氏名: XXX / 性別: XXX / 生年月日: XXX / 年齢: XXX / メールアドレス: XXX / 従業員区分: XXX / 入社日: XXX / 部署: XXX / 役職: XXX
7. 箇条書きではなく、各社員を1行ずつ並べてください。
8. できる限り詳細に回答してください。

{context}
"""


# ==========================================
# LLMレスポンスの一致判定用
# ==========================================
INQUIRY_NO_MATCH_ANSWER = "回答に必要な情報が見つかりませんでした。"
NO_DOC_MATCH_ANSWER = "該当資料なし"


# ==========================================
# エラー・警告メッセージ
# ==========================================
COMMON_ERROR_MESSAGE = "このエラーが繰り返し発生する場合は、管理者にお問い合わせください。"
INITIALIZE_ERROR_MESSAGE = "初期化処理に失敗しました。"
NO_DOC_MATCH_MESSAGE = """
    入力内容と関連する社内文書が見つかりませんでした。\n
    入力内容を変更してください。
"""
CONVERSATION_LOG_ERROR_MESSAGE = "過去の会話履歴の表示に失敗しました。"
GET_LLM_RESPONSE_ERROR_MESSAGE = "回答生成に失敗しました。"
DISP_ANSWER_ERROR_MESSAGE = "回答表示に失敗しました。"