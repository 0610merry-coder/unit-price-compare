#!/usr/bin/env python3
"""
Faster-Whisper文字起こしWebアプリ（Streamlit使用）
"""

import os
import sys
import time
import tempfile
import torch
import streamlit as st
from datetime import datetime
from faster_whisper import WhisperModel

# ページ設定
st.set_page_config(
    page_title="Faster-Whisper(Turbo対応) 文字起こしツール",
    page_icon="⚡",
    layout="wide"
)

# キャッシュ設定（モデルを再ロードしないようにする）
@st.cache_resource
def load_faster_whisper_model(model_name):
    """Faster-Whisperモデルをロードする（キャッシュ使用）"""
    device = "cuda" if torch.cuda.is_available() else "cpu"
    # CPU環境の場合はint8量子化で高速化＆省メモリ化を図る
    compute_type = "float16" if device == "cuda" else "int8"
    import os
    return WhisperModel(model_name, device=device, compute_type=compute_type)

def check_ffmpeg():
    """FFmpegがインストールされているか確認"""
    null_device = "NUL" if os.name == "nt" else "/dev/null"
    if os.system(f"ffmpeg -version > {null_device} 2>&1") != 0:
        st.error("⚠️ FFmpegがインストールされていません。")
        st.stop()

def get_available_models():
    """利用可能なモデルの一覧"""
    # faster-whisperではturboモデルに対応
    return ["turbo", "tiny", "base", "small", "medium", "large-v3"]

def format_elapsed_time(seconds):
    """経過時間を「分秒」形式で表示する"""
    seconds = max(0, int(seconds))
    minutes, remaining_seconds = divmod(seconds, 60)
    return f"{minutes}分{remaining_seconds:02d}秒"

def update_transcription_progress(progress_text, progress_bar, percent, elapsed_seconds):
    """文字起こし中の進捗率と経過時間を更新する"""
    safe_percent = min(100.0, max(0.0, percent))
    progress_bar.progress(int(safe_percent))
    progress_text.markdown(
        f"文字起こし実行中... **{safe_percent:.1f}%** / 開始から **{format_elapsed_time(elapsed_seconds)}**"
    )

def main():
    """メイン関数"""
    st.title("⚡ Faster-Whisper 高速文字起こしツール")
    st.markdown("""
    驚異的な速度を誇る **faster-whisper** を使用した文字起こしツールです。  
    特に **turbo (large-v3-turbo)** モデルを使うことで、CPU環境でもこれまでより高い精度とスピードを両立できます。
    """)

    # FFmpegの確認
    check_ffmpeg()

    # サイドバー設定
    st.sidebar.title("設定")

    # モデル選択
    model_option = st.sidebar.selectbox(
        "モデルサイズを選択",
        options=get_available_models(),
        index=0,  # 「turbo」をデフォルトに
        help="turboモデルが速度・精度のバランスに優れ、非常におすすめです。"
    )

    # 言語選択
    language_option = st.sidebar.selectbox(
        "言語を選択（自動検出する場合は空欄）",
        options=["", "en", "ja", "zh", "de", "fr", "es", "ko", "ru"],
        index=2,  # ja (日本語)をデフォルトに
        format_func=lambda x: {
            "": "自動検出",
            "en": "英語",
            "ja": "日本語",
            "zh": "中国語",
            "de": "ドイツ語",
            "fr": "フランス語",
            "es": "スペイン語",
            "ko": "韓国語",
            "ru": "ロシア語"
        }.get(x, x),
        help="音声の言語を指定します。自動検出も可能です。"
    )

    # デバイス情報表示
    device = "GPU (CUDA)" if torch.cuda.is_available() else "CPU"
    st.sidebar.info(f"使用デバイス: {device}")
    
    if device == "CPU":
        st.sidebar.warning("GPU不使用 (CPUモードでint8起動中)")

    # ファイルアップロード
    uploaded_file = st.file_uploader("音声ファイルをアップロード", type=["mp3", "wav", "m4a", "ogg", "flac"])

    if uploaded_file is not None:
        file_size_mb = uploaded_file.size / (1024 * 1024)
        st.info(f"ファイル: {uploaded_file.name} ({file_size_mb:.2f} MB)")
        st.audio(uploaded_file, format=f"audio/{uploaded_file.name.split('.')[-1]}")
        
        transcribe_button = st.button("文字起こし開始", type="primary")

        if transcribe_button:
            process_start = time.time()
            with st.spinner("文字起こし処理中... (turboモデルは初回少しダウンロード時間があります)"):
                with tempfile.NamedTemporaryFile(delete=False, suffix=f".{uploaded_file.name.split('.')[-1]}") as tmp_file:
                    tmp_file.write(uploaded_file.getvalue())
                    temp_filename = tmp_file.name

                try:
                    load_start = time.time()
                    progress_text = st.empty()
                    progress_text.text(f"モデルをロード中... (初回のみダウンロードあり) / 開始から {format_elapsed_time(time.time() - process_start)}")
                    
                    model = load_faster_whisper_model(model_option)
                    
                    load_end = time.time()
                    progress_text.text(f"モデルロード完了（{load_end - load_start:.2f}秒） / 開始から {format_elapsed_time(load_end - process_start)}")

                    transcribe_start = time.time()
                    progress_bar = st.progress(0)
                    update_transcription_progress(progress_text, progress_bar, 0.0, time.time() - process_start)
                    
                    options = {}
                    if language_option:
                        options["language"] = language_option
                        
                    # faster-whisperの実行 (segmentsはジェネレータで返る)
                    # beam_size=1に変更することで、探索にかかる計算を最小限に抑え、処理時間を劇的に短縮します。
                    segments, info = model.transcribe(temp_filename, beam_size=1, **options)
                    audio_duration = getattr(info, "duration", 0) or 0
                    
                    result_text = ""
                    table_data = []
                    timestamp_text = ""

                    # ジェネレータを回して実際の文字起こし処理を進める
                    for segment in segments:
                        text = segment.text
                        result_text += text
                        
                        start_formatted = str(datetime.utcfromtimestamp(segment.start).strftime('%H:%M:%S.%f'))[:-3]
                        end_formatted = str(datetime.utcfromtimestamp(segment.end).strftime('%H:%M:%S.%f'))[:-3]
                        
                        table_data.append({
                            "開始": start_formatted,
                            "終了": end_formatted,
                            "テキスト": text
                        })
                        timestamp_text += f"[{start_formatted} --> {end_formatted}] {text}\n"

                        elapsed_seconds = time.time() - process_start
                        if audio_duration > 0:
                            percent = (segment.end / audio_duration) * 100
                        else:
                            percent = 0.0
                        update_transcription_progress(progress_text, progress_bar, percent, elapsed_seconds)

                    transcribe_end = time.time()
                    
                    transcribe_time = transcribe_end - transcribe_start
                    total_time = transcribe_end - process_start
                    update_transcription_progress(progress_text, progress_bar, 100.0, total_time)

                    st.markdown("### 文字起こし結果")
                    st.success(f"処理完了（文字起こし: {transcribe_time:.2f}秒、合計: {total_time:.2f}秒） / 検出言語: {info.language} (確率: {info.language_probability:.2f})")

                    st.markdown("#### テキスト")
                    st.text_area("", value=result_text, height=200)

                    st.download_button(
                        label="テキストをダウンロード",
                        data=result_text,
                        file_name=f"{os.path.splitext(uploaded_file.name)[0]}_faster_transcript.txt",
                        mime="text/plain"
                    )

                    with st.expander("詳細（タイムスタンプ付き）"):
                        st.table(table_data)
                        st.download_button(
                            label="タイムスタンプ付きテキストをダウンロード",
                            data=timestamp_text,
                            file_name=f"{os.path.splitext(uploaded_file.name)[0]}_faster_transcript_timestamps.txt",
                            mime="text/plain"
                        )

                except Exception as e:
                    st.error(f"エラーが発生しました: {str(e)}")
                finally:
                    if os.path.exists(temp_filename):
                        try:
                            os.unlink(temp_filename)
                        except PermissionError:
                            pass 

    else:
        st.info("👆 音声ファイルをアップロードしてください")

if __name__ == "__main__":
    main()
