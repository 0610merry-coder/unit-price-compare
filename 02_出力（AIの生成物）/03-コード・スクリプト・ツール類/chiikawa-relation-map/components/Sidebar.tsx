"use client";

import { Edit2, Plus, Trash2 } from "lucide-react";
import { useEffect, useState } from "react";
import { relationLabels } from "@/lib/constants";
import type { GroupData, PersonNodeData, RelationEdgeData } from "@/types/graph";

type Props = {
  persons: PersonNodeData[];
  relations: RelationEdgeData[];
  groups: GroupData[];
  onAddPerson: () => void;
  onEditPerson: (person: PersonNodeData) => void;
  onDeletePerson: (id: string) => void;
  onAddRelation: () => void;
  onEditRelation: (relation: RelationEdgeData) => void;
  onDeleteRelation: (id: string) => void;
  onAddGroup: () => void;
  onEditGroup: (group: GroupData) => void;
  onDeleteGroup: (id: string) => void;
};

export function Sidebar({
  persons,
  relations,
  groups,
  onAddPerson,
  onEditPerson,
  onDeletePerson,
  onAddRelation,
  onEditRelation,
  onDeleteRelation,
  onAddGroup,
  onEditGroup,
  onDeleteGroup
}: Props) {
  const nameById = new Map<string, string>([
    ...persons.map((person) => [person.id, person.name] as [string, string]),
    ...groups.map((group) => [`group:${group.id}`, `グループ: ${group.name}`] as [string, string])
  ]);

  return (
    <aside className="flex h-full w-[360px] shrink-0 flex-col overflow-y-auto border-r border-slate-200 bg-white">
      <PanelTitle title="人物" onAdd={onAddPerson} />
      <div className="space-y-2 p-3">
        {persons.map((person) => (
          <div className="flex items-center gap-3 rounded-lg border border-slate-200 p-2" key={person.id}>
            <Avatar person={person} />
            <div className="min-w-0 flex-1">
              <div className="truncate text-sm font-black text-slate-900">{person.name}</div>
              {person.label && <div className="truncate text-xs font-bold text-rose-600">{person.label}</div>}
              <div className="truncate text-xs font-bold text-slate-500">
                {groups.find((group) => group.id === person.groupId)?.name ?? "グループなし"}
              </div>
            </div>
            <IconButton label="編集" onClick={() => onEditPerson(person)} icon={<Edit2 size={15} />} />
            <IconButton label="削除" onClick={() => onDeletePerson(person.id)} icon={<Trash2 size={15} />} />
          </div>
        ))}
      </div>

      <PanelTitle title="関係" onAdd={onAddRelation} />
      <div className="space-y-2 p-3">
        {relations.map((relation) => (
          <div className="rounded-lg border border-slate-200 p-3" key={relation.id}>
            <div className="flex items-start justify-between gap-2">
              <div className="min-w-0">
                <div className="truncate text-sm font-black text-slate-900">
                  {nameById.get(relation.source)} {relation.direction === "two-way" ? "↔" : "→"} {nameById.get(relation.target)}
                </div>
                <div className="text-xs font-bold text-slate-500">
                  {relation.label} / {relationLabels[relation.type]}
                </div>
              </div>
              <div className="flex gap-1">
                <IconButton label="編集" onClick={() => onEditRelation(relation)} icon={<Edit2 size={15} />} />
                <IconButton label="削除" onClick={() => onDeleteRelation(relation.id)} icon={<Trash2 size={15} />} />
              </div>
            </div>
          </div>
        ))}
      </div>

      <PanelTitle title="グループ" onAdd={onAddGroup} />
      <div className="space-y-2 p-3 pb-8">
        {groups.map((group) => (
          <div className="flex items-center gap-3 rounded-lg border border-slate-200 p-2" key={group.id}>
            <div className="h-8 w-8 rounded-md border border-slate-300" style={{ background: group.color }} />
            <div className="min-w-0 flex-1">
              <div className="truncate text-sm font-black text-slate-900">{group.name}</div>
              <div className="text-xs font-bold text-slate-500">{group.collapsed ? "折りたたみ中" : "表示中"}</div>
            </div>
            <IconButton label="編集" onClick={() => onEditGroup(group)} icon={<Edit2 size={15} />} />
            <IconButton label="削除" onClick={() => onDeleteGroup(group.id)} icon={<Trash2 size={15} />} />
          </div>
        ))}
      </div>
    </aside>
  );
}

function Avatar({ person }: { person: PersonNodeData }) {
  const [imageFailed, setImageFailed] = useState(false);

  useEffect(() => {
    setImageFailed(false);
  }, [person.image]);

  return (
    <div className="h-11 w-11 shrink-0 overflow-hidden rounded-full border border-white" style={{ background: person.color }}>
      {person.image && !imageFailed ? (
        <img
          src={person.image}
          alt={person.name}
          className="h-full w-full object-cover"
          loading="lazy"
          onError={() => setImageFailed(true)}
        />
      ) : (
        <div className="flex h-full w-full items-center justify-center text-xl">{person.icon || "?"}</div>
      )}
    </div>
  );
}

function PanelTitle({ title, onAdd }: { title: string; onAdd: () => void }) {
  return (
    <div className="sticky top-0 z-10 flex items-center justify-between border-y border-slate-200 bg-slate-50 px-4 py-3">
      <h2 className="text-sm font-black text-slate-800">{title}</h2>
      <button className="inline-flex items-center gap-1 rounded-md bg-rose-600 px-2 py-1 text-xs font-bold text-white" onClick={onAdd}>
        <Plus size={14} />
        追加
      </button>
    </div>
  );
}

function IconButton({ label, icon, onClick }: { label: string; icon: React.ReactNode; onClick: () => void }) {
  return (
    <button className="rounded-md p-1.5 text-slate-600 hover:bg-slate-100" type="button" aria-label={label} onClick={onClick}>
      {icon}
    </button>
  );
}
