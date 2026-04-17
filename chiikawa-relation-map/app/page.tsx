"use client";

import { useEffect, useMemo, useState } from "react";
import { ReactFlowProvider } from "@xyflow/react";
import { GroupModal } from "@/components/GroupModal";
import { PersonModal } from "@/components/PersonModal";
import { RelationGraph } from "@/components/RelationGraph";
import { RelationModal } from "@/components/RelationModal";
import { Sidebar } from "@/components/Sidebar";
import { Toolbar } from "@/components/Toolbar";
import { initialData, STORAGE_KEY } from "@/lib/constants";
import { downloadText } from "@/lib/image";
import { createForceLayout } from "@/lib/layout";
import { exportMapAsPng } from "@/lib/png";
import { loadMapData, normalizeMapData, saveMapData } from "@/lib/storage";
import type { GroupData, PersonNodeData, RelationEdgeData, RelationMapData } from "@/types/graph";

type ModalState =
  | { type: "person"; value?: PersonNodeData }
  | { type: "relation"; value?: RelationEdgeData }
  | { type: "group"; value?: GroupData }
  | null;

export default function Home() {
  const [data, setData] = useState<RelationMapData>(initialData);
  const [modal, setModal] = useState<ModalState>(null);
  const [saveMessage, setSaveMessage] = useState("");

  useEffect(() => {
    try {
      setData(loadMapData());
    } catch (error) {
      console.warn("初期データの読み込みに失敗しました。", error);
      setData(initialData);
    }
  }, []);

  useEffect(() => {
    saveMapData(data);
  }, [data]);

  const mapData = useMemo(() => data, [data]);

  function flashMessage(message: string) {
    setSaveMessage(message);
    window.setTimeout(() => setSaveMessage(""), 1800);
  }

  function update(next: RelationMapData) {
    setData(next);
  }

  function handleSave() {
    saveMapData(mapData);
    flashMessage("保存しました");
  }

  function handleImport(importedData: RelationMapData) {
    const normalizedData = normalizeMapData(importedData);
    setData(normalizedData);
    saveMapData(normalizedData);
    flashMessage("読み込みました");
  }

  function handleReset() {
    if (!window.confirm("保存データを消して、初期状態に戻します。よろしいですか？")) return;
    window.localStorage.removeItem(STORAGE_KEY);
    setData(initialData);
    flashMessage("初期化しました");
  }

  function upsertPerson(person: PersonNodeData) {
    setData((current) => {
      const exists = current.nodes.some((node) => node.id === person.id);
      return {
        ...current,
        nodes: exists ? current.nodes.map((node) => (node.id === person.id ? person : node)) : [...current.nodes, person]
      };
    });
    setModal(null);
  }

  function upsertRelation(relation: RelationEdgeData) {
    setData((current) => {
      const exists = current.edges.some((edge) => edge.id === relation.id);
      return {
        ...current,
        edges: exists ? current.edges.map((edge) => (edge.id === relation.id ? relation : edge)) : [...current.edges, relation]
      };
    });
    setModal(null);
  }

  function upsertGroup(group: GroupData) {
    setData((current) => {
      const exists = current.groups.some((item) => item.id === group.id);
      return {
        ...current,
        groups: exists ? current.groups.map((item) => (item.id === group.id ? group : item)) : [...current.groups, group]
      };
    });
    setModal(null);
  }

  async function exportPng() {
    try {
      await exportMapAsPng(mapData);
    } catch {
      window.alert("PNG保存に失敗しました。JSONで保存してから、もう一度試してください。");
    }
  }

  return (
    <main className="flex h-screen min-w-[980px] flex-col overflow-hidden bg-slate-50">
      <Toolbar
        onSave={handleSave}
        onExport={() => downloadText("chiikawa-relation-map.json", JSON.stringify(mapData, null, 2))}
        onImport={handleImport}
        onPng={exportPng}
        onLayout={() => setData(createForceLayout(mapData))}
        onReset={handleReset}
      />
      {saveMessage && (
        <div className="fixed right-5 top-20 z-40 rounded-md bg-slate-900 px-4 py-2 text-sm font-bold text-white shadow-soft">
          {saveMessage}
        </div>
      )}
      <div className="flex min-h-0 flex-1">
        <Sidebar
          persons={mapData.nodes}
          relations={mapData.edges}
          groups={mapData.groups}
          onAddPerson={() => setModal({ type: "person" })}
          onEditPerson={(value) => setModal({ type: "person", value })}
          onDeletePerson={(id) =>
            setData({
              ...mapData,
              nodes: mapData.nodes.filter((node) => node.id !== id),
              edges: mapData.edges.filter((edge) => edge.source !== id && edge.target !== id)
            })
          }
          onAddRelation={() => setModal({ type: "relation" })}
          onEditRelation={(value) => setModal({ type: "relation", value })}
          onDeleteRelation={(id) => setData({ ...mapData, edges: mapData.edges.filter((edge) => edge.id !== id) })}
          onAddGroup={() => setModal({ type: "group" })}
          onEditGroup={(value) => setModal({ type: "group", value })}
          onDeleteGroup={(id) =>
            setData({
              ...mapData,
              groups: mapData.groups.filter((group) => group.id !== id),
              nodes: mapData.nodes.map((node) => (node.groupId === id ? { ...node, groupId: undefined } : node)),
              edges: mapData.edges.filter((edge) => edge.source !== `group:${id}` && edge.target !== `group:${id}`)
            })
          }
        />
        <ReactFlowProvider>
          <RelationGraph data={mapData} onChange={update} onRelationCreated={upsertRelation} />
        </ReactFlowProvider>
      </div>

      {modal?.type === "person" && (
        <PersonModal person={modal.value} groups={mapData.groups} onSave={upsertPerson} onClose={() => setModal(null)} />
      )}
      {modal?.type === "relation" && (
        <RelationModal
          relation={modal.value}
          persons={mapData.nodes}
          groups={mapData.groups}
          onSave={upsertRelation}
          onClose={() => setModal(null)}
        />
      )}
      {modal?.type === "group" && <GroupModal group={modal.value} onSave={upsertGroup} onClose={() => setModal(null)} />}
    </main>
  );
}
