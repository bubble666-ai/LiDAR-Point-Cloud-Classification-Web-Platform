export interface PointRecord {
  x: number;
  y: number;
  z: number;
  classId: number;
  className: string;
}

export interface ClassStatsEntry {
  count: number;
  percent: number;
}

export interface ClassificationResponse {
  points: PointRecord[];
  classStats: Record<string, ClassStatsEntry>;
}

export interface ErrorResponse {
  detail: string;
}
