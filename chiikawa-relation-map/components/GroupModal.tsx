"use client";

import { useState } from "react";
import { groupPalette } from "@/lib/constants";
import type { GroupData } from "@/types/graph";
import { Modal } from "./Modal";

type Props = {
  group?: GroupData;
  onSave: (group: GroupData) => void;
  onClose: () => void;
};

export function GroupModal({ group, onSave, onClose }: Props) {
  const [form, setForm] = useState<GroupData>(
    group ?? {
      id: crypto.randomUUID(),
      name: "",
      color: groupPalette[0]
    }
  );

  return (
    <Modal title={group ? "グループを編集" : "グループを作成"} onClose={onClose}>
      <form
        className="space-y-4"
        onSubmit={(event) => {
          event.preventDefault();
          if (!form.name.trim()) return;
          onSave({ ...form, name: form.name.trim() });
        }}
      >
        <label className="block">
          <span className="text-sm font-bold text-slate-700">グループ名</span>
          <input
            className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2"
            value={form.name}
            onChange={(event) => setForm({ ...form, name: event.target.value })}
            placeholder="いつもの仲間"
          />
        </label>
        <label className="block">
          <span className="text-sm font-bold text-slate-700">背景色</span>
          <select
            className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2"
            value={form.color}
            onChange={(event) => setForm({ ...form, color: event.target.value })}
          >
            {groupPalette.map((color) => (
              <option value={color} key={color}>
                {color}
              </option>
            ))}
          </select>
        </label>
        <label className="flex items-center gap-2 text-sm font-bold text-slate-700">
          <input
            type="checkbox"
            checked={Boolean(form.collapsed)}
            onChange={(event) => setForm({ ...form, collapsed: event.target.checked })}
          />
          折りたたむ
        </label>
        <div className="flex justify-end gap-2 pt-2">
          <button className="rounded-md border border-slate-300 px-4 py-2 font-bold" type="button" onClick={onClose}>
            閉じる
          </button>
          <button className="rounded-md bg-rose-600 px-4 py-2 font-bold text-white" type="submit">
            保存
          </button>
        </div>
      </form>
    </Modal>
  );
}
