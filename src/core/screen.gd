extends RefCounted
## 畫面規格（定案第 4 題、ADR 0010、ADR 0013）：內部畫布 960×540，整數倍放大到螢幕（1080p 剛好兩倍）。
## 每格 48 像素：角色改成 64×96 後，48 格讓人和房子的比例、戰鬥棋盤的大小都剛好（ADR 0013）。

const SIZE := Vector2(960, 540)
const CELL := 48
## 對話文字用的字級：像素字型 12px 的整數倍才不會糊。介面小字用 12，對話用 24。
const SMALL_FONT := 12
const DIALOGUE_FONT := 24
