package com.aurelia.os

import android.content.Intent
import android.graphics.Color
import android.net.Uri
import android.os.Bundle
import android.webkit.JavascriptInterface
import android.webkit.ValueCallback
import android.webkit.WebChromeClient
import android.webkit.WebResourceRequest
import android.webkit.WebView
import android.webkit.WebViewClient
import androidx.activity.ComponentActivity
import androidx.activity.OnBackPressedCallback
import androidx.activity.result.contract.ActivityResultContracts
import androidx.core.view.WindowCompat
import org.json.JSONArray
import org.json.JSONObject

class MainActivity : ComponentActivity() {
    private lateinit var webView: WebView
    private var pendingFileCallback: ValueCallback<Array<Uri>>? = null

    private val imagePicker = registerForActivityResult(
        ActivityResultContracts.OpenMultipleDocuments()
    ) { uris ->
        val callback = pendingFileCallback
        pendingFileCallback = null
        if (uris.isNotEmpty()) {
            uris.forEach { uri ->
                try {
                    contentResolver.takePersistableUriPermission(
                        uri,
                        Intent.FLAG_GRANT_READ_URI_PERMISSION
                    )
                } catch (_: SecurityException) {
                    // Some providers grant a temporary read permission only.
                }
            }
            callback?.onReceiveValue(uris.toTypedArray())
        } else {
            callback?.onReceiveValue(null)
        }
    }

    /**
     * Narrow bridge for the local app drawer. The WebView only loads bundled
     * android_asset pages; external navigation is blocked by WebViewClient.
     * It exposes app labels/package names and launch requests, never file or
     * device settings access.
     */
    private class NativeAppsBridge(private val activity: MainActivity) {
        @JavascriptInterface
        fun getLaunchableApps(): String {
            val query = Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER)
            val entries = activity.packageManager.queryIntentActivities(query, 0)
                .asSequence()
                .filter { it.activityInfo.packageName != activity.packageName }
                .distinctBy { it.activityInfo.packageName }
                .map { info ->
                    val label = info.loadLabel(activity.packageManager).toString()
                    JSONObject()
                        .put("label", label)
                        .put("packageName", info.activityInfo.packageName)
                }
                .sortedBy { it.optString("label").lowercase() }
                .toList()
            return JSONArray(entries).toString()
        }

        @JavascriptInterface
        fun launchApp(packageName: String): Boolean {
            if (packageName.isBlank() || packageName.length > 255) return false
            val query = Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER)
            val isVisibleLauncherApp = activity.packageManager
                .queryIntentActivities(query, 0)
                .any { it.activityInfo.packageName == packageName }
            if (!isVisibleLauncherApp || packageName == activity.packageName) return false
            val launchIntent = activity.packageManager.getLaunchIntentForPackage(packageName)
                ?: return false
            launchIntent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            activity.runOnUiThread {
                try {
                    activity.startActivity(launchIntent)
                } catch (_: Exception) {
                    // The app may be disabled or removed between lookup and launch.
                }
            }
            return true
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        WindowCompat.setDecorFitsSystemWindows(window, true)
        window.statusBarColor = Color.rgb(7, 9, 15)
        window.navigationBarColor = Color.rgb(7, 9, 15)

        webView = WebView(this).apply {
            setBackgroundColor(Color.rgb(7, 9, 15))
            settings.javaScriptEnabled = true
            settings.domStorageEnabled = true
            settings.allowFileAccess = true
            settings.allowContentAccess = true
            settings.allowFileAccessFromFileURLs = false
            settings.allowUniversalAccessFromFileURLs = false
            settings.javaScriptCanOpenWindowsAutomatically = false
            settings.setSupportMultipleWindows(false)
            addJavascriptInterface(NativeAppsBridge(this@MainActivity), "AureliaNative")
            webViewClient = object : WebViewClient() {
                override fun shouldOverrideUrlLoading(
                    view: WebView,
                    request: WebResourceRequest
                ): Boolean {
                    val uri = request.url
                    return uri.scheme != "file" || !uri.path.orEmpty().startsWith("/android_asset/")
                }
            }
            webChromeClient = object : WebChromeClient() {
                override fun onShowFileChooser(
                    view: WebView,
                    filePathCallback: ValueCallback<Array<Uri>>,
                    fileChooserParams: FileChooserParams
                ): Boolean {
                    pendingFileCallback?.onReceiveValue(null)
                    pendingFileCallback = filePathCallback
                    imagePicker.launch(arrayOf("image/*"))
                    return true
                }
            }
        }
        setContentView(webView)
        webView.loadUrl("file:///android_asset/aurelia/index.html")

        onBackPressedDispatcher.addCallback(this, object : OnBackPressedCallback(true) {
            override fun handleOnBackPressed() {
                if (::webView.isInitialized && webView.canGoBack()) {
                    webView.goBack()
                } else {
                    moveTaskToBack(true)
                }
            }
        })
    }

    override fun onDestroy() {
        if (::webView.isInitialized) {
            webView.apply {
                stopLoading()
                loadUrl("about:blank")
                webChromeClient = null
                webViewClient = WebViewClient()
                removeJavascriptInterface("AureliaNative")
                destroy()
            }
        }
        pendingFileCallback?.onReceiveValue(null)
        pendingFileCallback = null
        super.onDestroy()
    }
}
