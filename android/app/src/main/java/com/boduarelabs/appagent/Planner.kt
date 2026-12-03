package com.boduarelabs.appagent

import org.json.JSONArray
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL

data class Step(
    val action: String,
    val x: Float = 0f,
    val y: Float = 0f,
    val text: String = "",
    val key: String = "enter",
    val seconds: Double = 1.0
) {
    override fun toString(): String = when (action) {
        "click" -> "click x=${x.toInt()} y=${y.toInt()}"
        "type" -> "type \"${text.take(40)}\""
        "key" -> "key $key"
        "wait" -> "wait ${seconds}s"
        else -> action
    }
}

/** Planner: template locale oppure VLM (cloud o llama-server in Termux su 127.0.0.1). */
object Planner {

    fun template(goal: String, cells: List<Cell>): List<Step> {
        val c = cells[cells.size / 2]
        return listOf(
            Step("click", c.x.toFloat(), c.y.toFloat()),
            Step("type", text = goal),
            Step("key", key = "enter")
        )
    }

    fun fromVlm(endpoint: String, goal: String, cells: List<Cell>, w: Int, h: Int): List<Step> {
        val cellTxt = cells.joinToString("\n") { "id=${it.id} x=${it.x} y=${it.y}" }
        val prompt = "Obiettivo: $goal\nSchermo ${w}x$h, celle:\n$cellTxt\n" +
            "Rispondi SOLO con JSON: [{\"action\":\"click\",\"x\":..,\"y\":..}, ...]. " +
            "Azioni: click, type {text}, key {key}, wait {seconds}."
        val body = JSONObject().put("prompt", prompt).put("n_predict", 512).toString()
        val url = URL(if (endpoint.endsWith("/completion")) endpoint else "$endpoint/completion")
        val conn = (url.openConnection() as HttpURLConnection).apply {
            requestMethod = "POST"
            setRequestProperty("Content-Type", "application/json")
            connectTimeout = 10000
            readTimeout = 120000
            doOutput = true
        }
        conn.outputStream.use { it.write(body.toByteArray()) }
        val resp = conn.inputStream.bufferedReader().readText()
        conn.disconnect()
        val txt = JSONObject(resp).optString("content", "")
        val start = txt.indexOf('[')
        val end = txt.lastIndexOf(']')
        if (start < 0 || end <= start) throw IllegalStateException("VLM senza JSON")
        return parse(JSONArray(txt.substring(start, end + 1)))
    }

    fun parse(arr: JSONArray): List<Step> {
        val out = mutableListOf<Step>()
        for (i in 0 until arr.length()) {
            val o = arr.getJSONObject(i)
            out.add(
                Step(
                    action = o.optString("action", "click"),
                    x = o.optDouble("x", 0.0).toFloat(),
                    y = o.optDouble("y", 0.0).toFloat(),
                    text = o.optString("text", ""),
                    key = o.optString("key", "enter"),
                    seconds = o.optDouble("seconds", 1.0)
                )
            )
        }
        return out
    }
}
