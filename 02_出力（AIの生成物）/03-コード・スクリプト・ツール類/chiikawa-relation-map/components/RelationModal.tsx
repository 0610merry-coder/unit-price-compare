"use client";

import { useState } from "react";
import { relationLabels } from "@/lib/constants";
import type { DirectionType, GroupData, PersonNodeData, RelationEdgeData, RelationType } from "@/types/graph";
import { Modal } from "./Modal";

type Props = {
  relation?: RelationEdgeData;
  persons: PersonNodeData[];
  groups: GroupData[];
  onSave: (relation: RelationEdgeData) => void;
  onClose: () => void;
};

export function RelationModal({ relation, persons, groups, onSave, onClose }: Props) {
  const endpointOptions = [
    ...persons.map((person) => ({ id: person.id, label: `人物: ${person.name}` })),
    ...groups.map((group) => ({ id: `group:${group.id}`, label: `グループ: ${group.name}` }))
  ];

  const [form, setForm] = useState<RelationEdgeData>(
    relation ?? {
      id: crypto.randomUUID(),
      source: endpointOptions[0]?.id ?? "",
      target: endpointOptions[1]?.id ?? endpointOptions[0]?.id ?? "",
      type: "friendship",
      label: "",
      direction: "two-way"
    }
  );

  function reverseDirection() {
    setForm((current) => ({
      ...current,
      source: current.target,
      target: current.source
    }));
  }

  return (
    <Modal title={relation ? "関係を編集" : "関係を追加"} onClose={onClose}>
      <form
        className="space-y-4"
        onSubmit={(event) => {
          event.preventDefault();
          if (!form.source || !form.target || form.source === form.target) return;
          onSave({ ...form, label: form.label.trim() || relationLabels[form.type] });
        }}
      >
        <div className="grid grid-cols-2 gap-3">
          <EndpointSelect
            label="接続元"
            value={form.source}
            options={endpointOptions}
            onChange={(source) => setForm({ ...form, source })}
          />
          <EndpointSelect
            label="接続先"
            value={form.target}
            options={endpointOptions}
            onChange={(target) => setForm({ ...form, target })}
          />
        </div>

        <div className="flex justify-center">
          <button
            className="rounded-md border border-slate-300 px-4 py-2 text-sm font-bold text-slate-700 hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-50"
            type="button"
            onClick={reverseDirection}
            disabled={!form.source || !form.target || form.source === form.target}
          >
            向きを反転
          </button>
        </div>

        <div className="grid grid-cols-2 gap-3">
          <label className="block">
            <span className="text-sm font-bold text-slate-700">関係タイプ</span>
            <select
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2"
              value={form.type}
              onChange={(event) => setForm({ ...form, type: event.target.value as RelationType })}
            >
              {Object.entries(relationLabels).map(([value, label]) => (
                <option value={value} key={value}>
                  {label}
                </option>
              ))}
            </select>
          </label>
          <label className="block">
            <span className="text-sm font-bold text-slate-700">矢印</span>
            <select
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2"
              value={form.direction}
              onChange={(event) => setForm({ ...form, direction: event.target.value as DirectionType })}
            >
              <option value="one-way">片方向</option>
              <option value="two-way">双方向</option>
            </select>
          </label>
        </div>

        <label className="block">
          <span className="text-sm font-bold text-slate-700">ラベル</span>
          <input
            className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2"
            value={form.label}
            onChange={(event) => setForm({ ...form, label: event.target.value })}
            placeholder="なかよし"
          />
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

function EndpointSelect({
  label,
  value,
  options,
  onChange
}: {
  label: string;
  value: string;
  options: Array<{ id: string; label: string }>;
  onChange: (value: string) => void;
}) {
  return (
    <label className="block">
      <span className="text-sm font-bold text-slate-700">{label}</span>
      <select className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2" value={value} onChange={(event) => onChange(event.target.value)}>
        {options.map((option) => (
          <option value={option.id} key={option.id}>
            {option.label}
          </option>
        ))}
      </select>
    </label>
  );
}
