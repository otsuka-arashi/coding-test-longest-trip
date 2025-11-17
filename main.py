"""
コーディングテスト: 最長片道きっぷの旅
メインプログラム

標準入力から路線網の定義を読み込み、
深さ優先探索（DFS）を用いて「同じ駅を2度通らない」という制約のもとで
最長の経路を探索し、その経路の駅IDを標準出力に出力する。
"""

import sys
from collections import defaultdict
from typing import List, Tuple, Dict, Set, Optional

# --- 型定義 ---
# (接続先駅ID, 距離)
Connection = Tuple[int, float]
# {駅ID: [(接続先1, 距離1), ...]}
StationConnections = Dict[int, List[Connection]]
# {駅ID1, 駅ID2, ...}
StationSet = Set[int]


def parse_route_line(
  line: str
) -> Optional[Tuple[int, int, float]]:
  """
  入力された1行をパース（解析）し、駅IDと距離のタプルを返す。

  Args:
    line: 標準入力から受け取った1行の文字列

  Returns:
    (駅A, 駅B, 距離) のタプル。
    もし行が空だったり、パースに失敗した場合は None を返す。
  """
  cleaned_line = line.strip()
  if not cleaned_line:
    return None

  try:
    segments = cleaned_line.split(',')
    if len(segments) != 3:
      return None

    station_id_1 = int(segments[0].strip())
    station_id_2 = int(segments[1].strip())
    route_distance = float(segments[2].strip())
    
    return (station_id_1, station_id_2, route_distance)

  except (ValueError, IndexError):
    # int/float変換失敗や要素数不足は、不正な行として扱う
    # (stderrへの警告出力は、ここでは行わない)
    return None


def build_connections_from_stdin() -> Tuple[StationConnections, StationSet]:
  """
  標準入力から路線情報を読み込み、グラフと駅IDセットを構築する。

  Returns:
    (station_connections, all_station_ids) のタプル。
  """
  station_connections: StationConnections = defaultdict(list)
  all_station_ids: StationSet = set()

  for line in sys.stdin:
    route_data = parse_route_line(line)
    
    if route_data:
      station_id_1, station_id_2, distance = route_data
      
      # 無向グラフとして両方向の接続情報を追加
      station_connections[station_id_1].append((station_id_2, distance))
      station_connections[station_id_2].append((station_id_1, distance))
      
      all_station_ids.add(station_id_1)
      all_station_ids.add(station_id_2)
      
  return station_connections, all_station_ids


class LongestPathSolver:
  """
  最長経路探索のロジックをカプセル化（内包）するクラス。
  グローバル変数の使用を避け、探索状態をインスタンス変数として管理する。
  """
  def __init__(
    self,
    connections: StationConnections,
    all_stations: StationSet
  ):
    self.connections = connections
    self.all_stations = all_stations
    
    # 探索結果を保持するインスタンス変数
    self.best_path: List[int] = []
    self.max_distance: float = 0.0

  def solve(self) -> List[int]:
    """
    全ての駅を始点として最長経路探索を実行する。

    Returns:
      発見した最長の経路（駅IDのリスト）
    """
    # 全ての駅をスタート地点として探索を実行
    for start_station_id in self.all_stations:
      self._dfs_explore(
        current_station=start_station_id,
        current_path=[start_station_id],
        current_distance=0.0,
        visited_stations={start_station_id}
      )
      
    return self.best_path

  def _dfs_explore(
    self,
    current_station: int,
    current_path: List[int],
    current_distance: float,
    visited_stations: Set[int]
  ) -> None:
    """
    深さ優先探索（DFS）で経路を再帰的に探索する。
    （クラスの内部でのみ使用する _ (アンダースコア) で始まるメソッド）
    """
    can_move_further = False
    for neighbor_station, distance in self.connections[current_station]:
      if neighbor_station not in visited_stations:
        can_move_further = True
        
        new_visited = visited_stations.copy()
        new_visited.add(neighbor_station)
        
        # (注) リストの `+` 演算は新しいリストを生成する
        new_path = current_path + [neighbor_station]
        new_distance = current_distance + distance
        
        # 次の駅へ、再帰的に探索を続ける
        self._dfs_explore(
          neighbor_station,
          new_path,
          new_distance,
          new_visited
        )

    # 「行き止まり」に着いた場合
    if not can_move_further:
      # 今の距離が、これまでの最長記録より長いか？
      if current_distance > self.max_distance:
        # クラスのインスタンス変数を更新する
        self.max_distance = current_distance
        self.best_path = current_path


def main() -> None:
  """
  プログラムのエントリーポイント。
  1. 入力を読み込みグラフを構築
  2. 探索クラス（Solver）を初期化
  3. 探索を実行
  4. 結果をフォーマットに従い標準出力
  """
  # 1. 入力とグラフ構築
  connections, all_stations = build_connections_from_stdin()
  
  if not all_stations:
    # 路線情報が空の場合、何もせず終了
    return

  # 2. 探索クラスの準備
  solver = LongestPathSolver(connections, all_stations)
  
  # 3. 探索の実行
  final_path = solver.solve()

  # 4. 最終結果の出力
  # 問題文の出力フォーマットに従い、
  # 「標準出力(stdout)」に駅IDを「\r\n」区切りで出力する。
  if final_path:
    for station_id in final_path:
      # print() は通常 \n (LF) で改行するが、
      # end="\r\n" を指定して改行コードを CRLF に変更する。
      print(station_id, end="\r\n")


if __name__ == "__main__":
  main()
  