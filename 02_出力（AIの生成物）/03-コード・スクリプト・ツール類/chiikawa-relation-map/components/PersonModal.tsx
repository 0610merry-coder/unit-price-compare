"use client";

import { useEffect, useRef, useState } from "react";
import { compressImage } from "@/lib/image";
import type { GroupData, PersonNodeData } from "@/types/graph";
import { Modal } from "./Modal";

type Props = {
  person?: PersonNodeData;
  groups: GroupData[];
  onSave: (person: PersonNodeData) => void;
  onClose: () => void;
};

const colors = ["#fef08a", "#bfdbfe", "#fbcfe8", "#bbf7d0", "#fecaca", "#ddd6fe", "#bae6fd"];

export function PersonModal({ person, groups, onSave, onClose }: Props) {
  const imageInputRef = useRef<HTMLInputElement | null>(null);
  const [inputKey, setInputKey] = useState(0);
  const [imageMessage, setImageMessage] = useState("");
  const [previewFailed, setPreviewFailed] = useState(false);
  const [form, setForm] = useState<PersonNodeData>(
    person ?? {
      id: crypto.randomUUID(),
      name: "",
      icon: "🌼",
      color: colors[0],
      position: { x: 260 + Math.random() * 180, y: 180 + Math.random() * 160 }
    }
  );
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (person) setForm(person);
    resetFileInput();
    setPreviewFailed(false);
    setImageMessage("");
  }, [person]);

  async function handleImage(file?: File) {
    if (!file) return;
    setBusy(true);
    setImageMessage("画像を読み込み中です。");
    try {
      const image = await compressImage(file);
      setForm((current) => ({ ...current, image }));
      setPreviewFailed(false);
      setImageMessage("画像を設定しました。最後に保存を押してください。");
    } catch (error) {
      setPreviewFailed(true);
      setImageMessage(error instanceof Error ? error.message : "画像の読み込みに失敗しました。");
    } finally {
      resetFileInput();
      setBusy(false);
    }
  }

  function removeImage() {
    setForm((current) => ({ ...current, image: undefined }));
    setPreviewFailed(false);
    setImageMessage("画像を外しました。新しい画像を選べます。");
    resetFileInput();
  }

  function resetFileInput() {
    if (imageInputRef.current) imageInputRef.current.value = "";
    setInputKey((current) => current + 1);
  }

  return (
    <Modal title={person ? "人物を編集" : "人物を追加"} onClose={onClose}>
      <form
        className="space-y-4"
        onSubmit={(event) => {
          event.preventDefault();
          if (!form.name.trim()) return;
          const label = form.label?.trim();
          onSave({ ...form, name: form.name.trim(), label: label || undefined });
        }}
      >
        <label className="block">
          <span className="text-sm font-bold text-slate-700">名前</span>
          <input
            className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2"
            value={form.name}
            onChange={(event) => setForm({ ...form, name: event.target.value })}
            placeholder="ちいかわ"
          />
        </label>
        <label className="block">
          <span className="text-sm font-bold text-slate-700">ラベル</span>
          <input
            className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2"
            value={form.label ?? ""}
            onChange={(event) => setForm({ ...form, label: event.target.value })}
            placeholder="例：主人公 / 討伐仲間 / 友達"
          />
        </label>
        <div className="grid grid-cols-2 gap-3">
          <label className="block">
            <span className="text-sm font-bold text-slate-700">アイコン</span>
            <input
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2"
              value={form.icon}
              onChange={(event) => setForm({ ...form, icon: event.target.value })}
              maxLength={4}
            />
          </label>
          <label className="block">
            <span className="text-sm font-bold text-slate-700">色</span>
            <select
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2"
              value={form.color}
              onChange={(event) => setForm({ ...form, color: event.target.value })}
            >
              {colors.map((color) => (
                <option value={color} key={color}>
                  {color}
                </option>
              ))}
            </select>
          </label>
        </div>
        <label className="block">
          <span className="text-sm font-bold text-slate-700">画像</span>
          <input
            key={inputKey}
            ref={imageInputRef}
            className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2"
            type="file"
            accept="image/*"
            disabled={busy}
            onChange={(event) => handleImage(event.target.files?.[0])}
          />
        </label>
        {imageMessage && <div className="rounded-md bg-slate-100 px-3 py-2 text-sm font-bold text-slate-700">{imageMessage}</div>}
        {form.image && !previewFailed && (
          <div className="flex items-center gap-3">
            <img
              src={form.image}
              alt=""
              className="h-14 w-14 rounded-full object-cover"
              onError={() => {
                setPreviewFailed(true);
                setImageMessage("画像を表示できませんでした。別の画像を選んでください。");
              }}
            />
            <button className="rounded-md border border-slate-300 px-3 py-2 text-sm font-bold" type="button" onClick={removeImage}>
              画像を外す
            </button>
          </div>
        )}
        <label className="block">
          <span className="text-sm font-bold text-slate-700">グループ</span>
          <select
            className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2"
            value={form.groupId ?? ""}
            onChange={(event) => setForm({ ...form, groupId: event.target.value || undefined })}
          >
            <option value="">なし</option>
            {groups.map((group) => (
              <option value={group.id} key={group.id}>
                {group.name}
              </option>
            ))}
          </select>
        </label>
        <div className="flex justify-end gap-2 pt-2">
          <button className="rounded-md border border-slate-300 px-4 py-2 font-bold" type="button" onClick={onClose}>
            閉じる
          </button>
          <button className="rounded-md bg-rose-600 px-4 py-2 font-bold text-white" type="submit" disabled={busy}>
            {busy ? "処理中" : "保存"}
          </button>
        </div>
      </form>
    </Modal>
  );
}
