package com.boduarelabs.appagent

import android.app.Activity
import android.graphics.Bitmap
import android.os.Bundle
import android.widget.ArrayAdapter
import android.widget.Button
import android.widget.EditText
import android.widget.ImageView
import android.widget.ListView
import android.widget.TextView
import android.widget.Toast

class MainActivity : Activity() {

    private val plan = mutableListOf<Step>()
    private lateinit var adapter: ArrayAdapter<String>
    private var cells: List<Cell> = emptyList()
    private var shotW = 0
    private var shotH = 0

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        val goal = findViewById<EditText>(R.id.goal)
        val list = findViewById<ListView>(R.id.plan)
        val preview = findViewById<ImageView>(R.id.preview)
        val logView = findViewById<TextView>(R.id.log)
        adapter = ArrayAdapter(this, android.R.layout.simple_list_item_1, mutableListOf())
        list.adapter = adapter

        fun say(m: String) {
            runOnUiThread { logView.append(m + "\n") }
        }

        fun refresh() {
            adapter.clear()
            adapter.addAll(plan.mapIndexed { i, s -> "${i + 1}. $s" })
        }

        findViewById<Button>(R.id.btnShot).setOnClickListener {
            val svc = AgentService.instance
            if (svc == null) {
                Toast.makeText(this, "Abilita AppAgent in Accessibilità", Toast.LENGTH_LONG).show()
                return@setOnClickListener
            }
            svc.shot { bmp: Bitmap? ->
                if (bmp == null) {
                    say("Screenshot non disponibile (serve Android 11+)")
                    return@shot
                }
                shotW = bmp.width
                shotH = bmp.height
                val (view, cs) = Grounding.numbered(bmp, 8)
                cells = cs
                preview.setImageBitmap(view)
                say("vista numerata: ${cs.size} celle ${shotW}x$shotH")
            }
        }

        findViewById<Button>(R.id.btnPlan).setOnClickListener {
            if (cells.isEmpty()) {
                say("Prima fai la vista (1)")
                return@setOnClickListener
            }
            plan.clear()
            plan.addAll(Planner.template(goal.text.toString(), cells))
            refresh()
            say("piano template: ${plan.size} passi (modificabile)")
        }

        list.setOnItemLongClickListener { _, _, pos, _ ->
            plan.removeAt(pos)
            refresh()
            true
        }

        findViewById<Button>(R.id.btnRun).setOnClickListener {
            Thread {
                Executor.run(plan.toList()) { say(it) }
            }.start()
        }
    }
}
