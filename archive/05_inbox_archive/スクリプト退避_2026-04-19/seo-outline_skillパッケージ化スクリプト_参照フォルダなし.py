"""
seo-outline スキルを .skill ファイルにパッケージ化するスクリプト
使い方: python package_seo_outline.py
"""
import zipfile
from pathlib import Path

skill_path = Path(__file__).parent / "seo-outline"
output_file = Path(__file__).parent / "seo-outline.skill"

if not skill_path.exists():
    print(f"エラー: スキルフォルダが見つかりません: {skill_path}")
    exit(1)

skill_md = skill_path / "SKILL.md"
if not skill_md.exists():
    print(f"エラー: SKILL.md が見つかりません: {skill_md}")
    exit(1)

print(f"パッケージ中: {skill_path}")
print()

exclude_dirs = {"__pycache__", "node_modules", "evals"}
exclude_files = {".DS_Store"}
exclude_exts = {".pyc"}

with zipfile.ZipFile(str(output_file), 'w', zipfile.ZIP_DEFLATED) as zipf:
    for file_path in skill_path.rglob('*'):
        if not file_path.is_file():
            continue
        rel = file_path.relative_to(skill_path.parent)
        parts = rel.parts
        if any(part in exclude_dirs for part in parts):
            continue
        if file_path.name in exclude_files:
            continue
        if file_path.suffix in exclude_exts:
            continue
        zipf.write(str(file_path), str(rel))
        print(f"  追加: {rel}")

print()
print(f"✅ 完了: {output_file}")
print(f"   サイズ: {output_file.stat().st_size:,} bytes")
