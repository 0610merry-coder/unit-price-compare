"use client";

import { Handle, Position, type NodeProps } from "@xyflow/react";
import { useEffect, useState } from "react";
import type { PersonNodeData } from "@/types/graph";

export function PersonNode({ data, selected }: NodeProps) {
  const person = data as PersonNodeData;
  const [imageFailed, setImageFailed] = useState(false);

  useEffect(() => {
    setImageFailed(false);
  }, [person.image]);

  return (
    <div
      className={[
        "relative flex h-[86px] w-[86px] flex-col items-center justify-center rounded-full border-2 bg-white shadow-soft transition",
        selected ? "border-rose-500" : "border-white"
      ].join(" ")}
      style={{ background: person.color }}
    >
      <Handle type="target" position={Position.Left} />
      <div className="h-12 w-12 overflow-hidden rounded-full border-2 border-white bg-white shadow-sm">
        {person.image && !imageFailed ? (
          <img
            src={person.image}
            alt={person.name}
            loading="lazy"
            className="h-full w-full object-cover"
            draggable={false}
            onError={() => setImageFailed(true)}
          />
        ) : (
          <div className="flex h-full w-full items-center justify-center text-2xl">{person.icon || "?"}</div>
        )}
      </div>
      <div className="mt-1 max-w-[74px] truncate rounded bg-white/85 px-1 text-center text-[11px] font-bold text-slate-800">
        {person.name}
      </div>
      {person.label && (
        <div className="absolute left-1/2 top-[88px] max-w-[112px] -translate-x-1/2 truncate rounded bg-slate-900 px-2 py-0.5 text-center text-[10px] font-bold text-white shadow-sm">
          {person.label}
        </div>
      )}
      <Handle type="source" position={Position.Right} />
    </div>
  );
}
