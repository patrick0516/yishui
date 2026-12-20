extends RefCounted
## 畫面規格（定案第 4 題、ADR 0010）：內部畫布 960×540，每格 32 像素，整數倍放大到螢幕（1080p 剛好兩倍）。

const SIZE := Vector2(960, 540)
const CELL := 32
## 對話文字用的字級：像素字型 12px 的整數倍才不會糊。介面小字用 12，對話用 24。
const SMALL_FONT := 12
const DIALOGUE_FONT := 24
