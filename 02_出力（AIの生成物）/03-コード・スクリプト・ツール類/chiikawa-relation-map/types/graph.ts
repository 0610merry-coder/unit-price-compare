export type RelationType = "friendship" | "hostility" | "support" | "unknown";
export type DirectionType = "one-way" | "two-way";

export type PersonNodeData = {
  id: string;
  name: string;
  label?: string;
  icon: string;
  color: string;
  image?: string;
  groupId?: string;
  position: { x: number; y: number };
};

export type RelationEdgeData = {
  id: string;
  source: string;
  target: string;
  type: RelationType;
  label: string;
  direction: DirectionType;
};

export type GroupData = {
  id: string;
  name: string;
  color: string;
  collapsed?: boolean;
};

export type RelationMapData = {
  nodes: PersonNodeData[];
  edges: RelationEdgeData[];
  groups: GroupData[];
};
