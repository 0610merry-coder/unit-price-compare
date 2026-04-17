"use client";

import { Handle, Position, type NodeProps } from "@xyflow/react";
import type { GroupData } from "@/types/graph";

export function GroupBoxNode({ data, selected }: NodeProps) {
  const payload = data as { group: GroupData; childCount: number };

  return (
    <div
      className={[
        "h-full w-full rounded-lg border-2 border-dashed p-3",
        selected ? "border-rose-500" : "border-slate-400"
      ].join(" ")}
      style={{ backgroundColor: payload.group.color }}
    >
      <Handle type="target" position={Position.Left} />
      <Handle type="source" position={Position.Right} />
      <Handle type="target" position={Position.Top} />
      <Handle type="source" position={Position.Bottom} />
      <div className="inline-flex rounded bg-white/90 px-2 py-1 text-xs font-bold text-slate-700 shadow-sm">
        {payload.group.name} / {payload.childCount}人
      </div>
    </div>
  );
}
