"use client";

import { useCallback, useMemo, useRef } from "react";
import {
  Background,
  BackgroundVariant,
  ReactFlow,
  type Node,
  type NodeTypes,
  type OnConnect,
  type OnNodeDrag
} from "@xyflow/react";
import { relationLabels } from "@/lib/constants";
import { toFlowEdges, toFlowNodes } from "@/lib/graph";
import type { RelationEdgeData, RelationMapData } from "@/types/graph";
import { GroupBoxNode } from "./nodes/GroupBoxNode";
import { PersonNode } from "./nodes/PersonNode";

type Props = {
  data: RelationMapData;
  onChange: (data: RelationMapData) => void;
  onRelationCreated: (edge: RelationEdgeData) => void;
};

const nodeTypes: NodeTypes = {
  person: PersonNode,
  groupBox: GroupBoxNode
};

export function RelationGraph({ data, onChange, onRelationCreated }: Props) {
  const groupDragStart = useRef<{ id: string; x: number; y: number } | null>(null);

  const flowNodes = useMemo(() => toFlowNodes(data.nodes, data.groups), [data.nodes, data.groups]);
  const flowEdges = useMemo(() => {
    const nodeIds = new Set(flowNodes.map((node) => node.id));
    return toFlowEdges(data.edges.filter((edge) => nodeIds.has(edge.source) && nodeIds.has(edge.target)));
  }, [data.edges, flowNodes]);

  const handleNodeDragStart: OnNodeDrag = (_, node) => {
    if (node.id.startsWith("group:")) {
      groupDragStart.current = { id: node.id.replace("group:", ""), x: node.position.x, y: node.position.y };
    }
  };

  const handleNodeDragStop: OnNodeDrag = (_, node) => {
    if (node.id.startsWith("group:")) {
      const start = groupDragStart.current;
      if (!start) return;
      const dx = node.position.x - start.x;
      const dy = node.position.y - start.y;
      onChange({
        ...data,
        nodes: data.nodes.map((person) =>
          person.groupId === start.id
            ? { ...person, position: { x: person.position.x + dx, y: person.position.y + dy } }
            : person
        )
      });
      groupDragStart.current = null;
      return;
    }

    onChange({
      ...data,
      nodes: data.nodes.map((person) => (person.id === node.id ? { ...person, position: node.position } : person))
    });
  };

  const handleConnect: OnConnect = useCallback(
    (connection) => {
      if (!connection.source || !connection.target || connection.source === connection.target) return;
      onRelationCreated({
        id: crypto.randomUUID(),
        source: connection.source,
        target: connection.target,
        type: "unknown",
        label: relationLabels.unknown,
        direction: "one-way"
      });
    },
    [onRelationCreated]
  );

  return (
    <div className="h-full w-full bg-slate-50">
      <ReactFlow
        nodes={flowNodes as Node[]}
        edges={flowEdges}
        nodeTypes={nodeTypes}
        onConnect={handleConnect}
        onNodeDragStart={handleNodeDragStart}
        onNodeDragStop={handleNodeDragStop}
        fitView
        minZoom={0.25}
        maxZoom={1.8}
        deleteKeyCode={null}
        nodesDraggable
        nodesConnectable
        elementsSelectable
        panOnDrag
        zoomOnScroll
      >
        <Background color="#cbd5e1" gap={22} variant={BackgroundVariant.Dots} />
      </ReactFlow>
    </div>
  );
}
