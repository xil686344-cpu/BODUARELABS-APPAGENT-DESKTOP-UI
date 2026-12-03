package com.boduarelabs.appagent

import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint

data class Cell(val id: Int, val x: Int, val y: Int)

/** Overlay numerato stile Desktop V2: il VLM sceglie una cella, noi mappiamo x,y. */
object Grounding {

    fun numbered(src: Bitmap, n: Int = 8): Pair<Bitmap, List<Cell>> {
        val out = src.copy(Bitmap.Config.ARGB_8888, true)
        val canvas = Canvas(out)
        val line = Paint().apply {
            color = Color.RED
            style = Paint.Style.STROKE
            strokeWidth = 2f
        }
        val text = Paint().apply {
            color = Color.RED
            textSize = 28f
        }
        val cells = mutableListOf<Cell>()
        val w = out.width.toFloat()
        val h = out.height.toFloat()
        var id = 1
        for (r in 0 until n) {
            for (c in 0 until n) {
                val x0 = c * w / n
                val y0 = r * h / n
                val x1 = (c + 1) * w / n
                val y1 = (r + 1) * h / n
                canvas.drawRect(x0, y0, x1, y1, line)
                canvas.drawText(id.toString(), x0 + 6, y0 + 30, text)
                cells.add(Cell(id, ((x0 + x1) / 2).toInt(), ((y0 + y1) / 2).toInt()))
                id++
            }
        }
        return out to cells
    }
}
