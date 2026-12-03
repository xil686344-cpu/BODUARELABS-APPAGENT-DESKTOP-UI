package com.boduarelabs.appagent

import android.accessibilityservice.AccessibilityService
import android.accessibilityservice.GestureDescription
import android.graphics.Bitmap
import android.graphics.Path
import android.os.Build
import android.os.Bundle
import android.view.Display
import android.view.accessibility.AccessibilityEvent
import android.view.accessibility.AccessibilityNodeInfo

/** Servizio che tocca, scorre, scrive e fotografa lo schermo. Senza root. */
class AgentService : AccessibilityService() {

    companion object {
        var instance: AgentService? = null
            private set
    }

    override fun onServiceConnected() {
        instance = this
    }

    override fun onAccessibilityEvent(event: AccessibilityEvent?) {}
    override fun onInterrupt() {}
    override fun onUnbind(intent: android.content.Intent?): Boolean {
        if (instance === this) instance = null
        return super.onUnbind(intent)
    }

    private fun gesture(x0: Float, y0: Float, x1: Float, y1: Float, ms: Long): Boolean {
        val path = Path()
        path.moveTo(x0, y0)
        if (x0 != x1 || y0 != y1) path.lineTo(x1, y1)
        val stroke = GestureDescription.StrokeDescription(path, 0, ms)
        return dispatchGesture(GestureDescription.Builder().addStroke(stroke).build(), null, null)
    }

    fun tap(x: Float, y: Float): Boolean = gesture(x, y, x, y, 80)

    fun swipe(x0: Float, y0: Float, x1: Float, y1: Float, ms: Long = 400): Boolean =
        gesture(x0, y0, x1, y1, ms)

    fun inputText(text: String): Boolean {
        val node: AccessibilityNodeInfo =
            findFocus(AccessibilityNodeInfo.FOCUS_INPUT) ?: return false
        val args = Bundle()
        args.putCharSequence(AccessibilityNodeInfo.ACTION_ARGUMENT_SET_TEXT_CHARSEQUENCE, text)
        val ok = node.performAction(AccessibilityNodeInfo.ACTION_SET_TEXT, args)
        node.recycle()
        return ok
    }

    /** Screenshot senza permessi extra su API 30+. Chiama cb sul main thread. */
    fun shot(cb: (Bitmap?) -> Unit) {
        if (Build.VERSION.SDK_INT < 30) {
            cb(null) // serve Android 11+; vedi README (MediaProjection futuro)
            return
        }
        takeScreenshot(
            Display.DEFAULT_DISPLAY,
            mainExecutor,
            object : AccessibilityService.ScreenshotCallback {
                override fun onScreenshot(result: AccessibilityService.ScreenshotResult) {
                    val hb = result.hardwareBuffer
                    var bmp = Bitmap.wrapHardwareBuffer(hb, result.colorSpace)
                    bmp = bmp?.copy(Bitmap.Config.ARGB_8888, false)
                    hb.close()
                    cb(bmp)
                }
            }
        )
    }
}
