"""
このファイルは、画面表示以外の様々な関数定義のファイルです。
"""

############################################################
# ライブラリの読み込み
############################################################
import os
from dotenv import load_dotenv
import streamlit as st
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage
from langchain_openai import ChatOpenAI
from langchain.chains import create_history_aware_retriever, create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
import constants as ct
import pandas as pd


############################################################
# 設定関連
############################################################
# 「.env」ファイルで定義した環境変数の読み込み
load_dotenv()


############################################################
# 関数定義
############################################################

def get_source_icon(source):
    """
    メッセージと一緒に表示するアイコンの種類を取得

    Args:
        source: 参照元のありか

    Returns:
        メッセージと一緒に表示するアイコンの種類
    """
    # 参照元がWebページの場合とファイルの場合で、取得するアイコンの種類を変える
    if source.startswith("http"):
        icon = ct.LINK_SOURCE_ICON
    else:
        icon = ct.DOC_SOURCE_ICON
    
    return icon


def build_error_message(message):
    """
    エラーメッセージと管理者問い合わせテンプレートの連結

    Args:
        message: 画面上に表示するエラーメッセージ

    Returns:
        エラーメッセージと管理者問い合わせテンプレートの連結テキスト
    """
    return "\n".join([message, ct.COMMON_ERROR_MESSAGE])


def get_llm_response(chat_message):
    """
    LLMからの回答取得

    Args:
        chat_message: ユーザー入力値

    Returns:
        LLMからの回答
    """
    # LLMのオブジェクトを用意
    llm = ChatOpenAI(model_name=ct.MODEL, temperature=ct.TEMPERATURE)

    # 会話履歴なしでもLLMに理解してもらえる、独立した入力テキストを取得するためのプロンプトテンプレートを作成
    question_generator_template = ct.SYSTEM_PROMPT_CREATE_INDEPENDENT_TEXT
    question_generator_prompt = ChatPromptTemplate.from_messages(
        [
            ("system", question_generator_template),
            MessagesPlaceholder("chat_history"),
            ("human", "{input}")
        ]
    )

    # モードによってLLMから回答を取得する用のプロンプトを変更
    if st.session_state.mode == ct.ANSWER_MODE_1:
        # モードが「社内文書検索」の場合のプロンプト
        question_answer_template = ct.SYSTEM_PROMPT_DOC_SEARCH
    else:
        # モードが「社内問い合わせ」の場合のプロンプト
        question_answer_template = ct.SYSTEM_PROMPT_INQUIRY
    # LLMから回答を取得する用のプロンプトテンプレートを作成
    question_answer_prompt = ChatPromptTemplate.from_messages(
        [
            ("system", question_answer_template),
            MessagesPlaceholder("chat_history"),
            ("human", "{input}")
        ]
    )

    # 会話履歴なしでもLLMに理解してもらえる、独立した入力テキストを取得するためのRetrieverを作成
    history_aware_retriever = create_history_aware_retriever(
        llm, st.session_state.retriever, question_generator_prompt
    )

    # LLMから回答を取得する用のChainを作成
    question_answer_chain = create_stuff_documents_chain(llm, question_answer_prompt)
    # 「RAG x 会話履歴の記憶機能」を実現するためのChainを作成
    chain = create_retrieval_chain(history_aware_retriever, question_answer_chain)

    # LLMへのリクエストとレスポンス取得
    llm_response = chain.invoke({"input": chat_message, "chat_history": st.session_state.chat_history})
    llm_response["input"] = chat_message
    # LLMレスポンスを会話履歴に追加
    st.session_state.chat_history.extend([HumanMessage(content=chat_message),AIMessage(content=llm_response["answer"])])


    return llm_response


def get_hr_employees_dataframe(csv_path):
    """
    社員名簿.csv から人事部の従業員情報をDataFrameで取得する

    Args:
        csv_path: CSVファイルパス

    Returns:
        人事部の従業員情報のみを含むDataFrame
    """
    # CSV読み込み
    dataframe = pd.read_csv(csv_path)

    # 人事部のみ抽出
    hr_dataframe = dataframe[dataframe["部署"] == "人事部"].copy()

    # 表示したいカラムを整理
    display_columns = [
        "社員ID",
        "氏名（フルネーム）",
        "性別",
        "生年月日",
        "年齢",
        "メールアドレス",
        "従業員区分",
        "入社日",
        "部署",
        "役職"
    ]

    hr_dataframe = hr_dataframe[display_columns]

    return hr_dataframe


def convert_dataframe_to_scroll_text(dataframe):
    """
    DataFrameを横スクロール表示しやすいテキストに変換する

    Args:
        dataframe: 表示対象のDataFrame

    Returns:
        ヘッダー行付きの文字列
    """

    # ヘッダー行（1行目）
    header = "社員ID / 氏名 / 性別 / 生年月日 / 年齢 / メールアドレス / 従業員区分 / 入社日 / 部署 / 役職"

    lines = []

    # 各行を「1行テキスト」に変換
    for _, row in dataframe.iterrows():
        line = (
            f"{row['社員ID']} / "
            f"{row['氏名（フルネーム）']} / "
            f"{row['性別']} / "
            f"{row['生年月日']} / "
            f"{row['年齢']} / "
            f"{row['メールアドレス']} / "
            f"{row['従業員区分']} / "
            f"{row['入社日']} / "
            f"{row['部署']} / "
            f"{row['役職']}"
        )
        lines.append(line)

    # ヘッダー + 本文を結合
    return header + "\n" + "\n".join(lines)