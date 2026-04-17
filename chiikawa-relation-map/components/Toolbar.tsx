"use client";

import { Download, ImageDown, RotateCcw, Save, Shuffle, Upload } from "lucide-react";
import { useRef } from "react";
import type { RelationMapData } from "@/types/graph";

type Props = {
  onSave: () => void;
  onExport: () => void;
  onImport: (data: RelationMapData) => void;
  onPng: () => void;
  onLayout: () => void;
  onReset: () => void;
};

export function Toolbar({ onSave, onExport, onImport, onPng, onLayout, onReset }: Props) {
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  async function handleImport(file?: File) {
    if (!file) return;
    try {
      const text = await file.text();
      const parsed = JSON.parse(text) as RelationMapData;
      if (!isRelationMapData(parsed)) {
        window.alert("相関図のJSONファイルを選んでください。");
        return;
      }
      if (!window.confirm("現在の相関図を、このJSONで置き換えます。よろしいですか？")) return;
      onImport(parsed);
    } catch {
      window.alert("JSONの読み込みに失敗しました。");
    } finally {
      if (fileInputRef.current) fileInputRef.current.value = "";
    }
  }

  return (
    <header className="flex h-16 shrink-0 items-center justify-between border-b border-slate-200 bg-white px-5">
      <div>
        <h1 className="text-lg font-black text-slate-900">ちいかわ相関図メーカー</h1>
        <p className="text-xs font-bold text-slate-500">人物・画像・関係・グループをその場で編集</p>
      </div>
      <div className="flex gap-2">
        <button className="inline-flex items-center gap-2 rounded-md bg-slate-900 px-3 py-2 text-sm font-bold text-white" onClick={onSave}>
          <Save size={16} />
          保存
        </button>
        <input
          ref={fileInputRef}
          type="file"
          accept="application/json,.json"
          className="hidden"
          onChange={(event) => handleImport(event.target.files?.[0])}
        />
        <button
          className="inline-flex items-center gap-2 rounded-md border border-slate-300 px-3 py-2 text-sm font-bold"
          onClick={() => fileInputRef.current?.click()}
        >
          <Upload size={16} />
          読込
        </button>
        <button className="inline-flex items-center gap-2 rounded-md border border-slate-300 px-3 py-2 text-sm font-bold" onClick={onExport}>
          <Download size={16} />
          JSON
        </button>
        <button className="inline-flex items-center gap-2 rounded-md border border-slate-300 px-3 py-2 text-sm font-bold" onClick={onPng}>
          <ImageDown size={16} />
          PNG
        </button>
        <button className="inline-flex items-center gap-2 rounded-md bg-emerald-600 px-3 py-2 text-sm font-bold text-white" onClick={onLayout}>
          <Shuffle size={16} />
          自動配置
        </button>
        <button className="inline-flex items-center gap-2 rounded-md border border-slate-300 px-3 py-2 text-sm font-bold" onClick={onReset}>
          <RotateCcw size={16} />
          初期化
        </button>
      </div>
    </header>
  );
}

function isRelationMapData(value: RelationMapData) {
  return (
    value &&
    Array.isArray(value.nodes) &&
    Array.isArray(value.edges) &&
    Array.isArray(value.groups) &&
    value.nodes.every((node) => typeof node.id === "string" && typeof node.name === "string" && Boolean(node.position)) &&
    value.edges.every((edge) => typeof edge.id === "string" && typeof edge.source === "string" && typeof edge.target === "string") &&
    value.groups.every((group) => typeof group.id === "string" && typeof group.name === "string")
  );
}
