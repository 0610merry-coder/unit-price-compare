package com.example.toddler_train_app

import android.speech.tts.TextToSpeech
import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.MethodChannel
import java.util.Locale

class MainActivity : FlutterActivity(), TextToSpeech.OnInitListener {
    private val voiceChannelName = "toddler_train_app/voice"
    private val departureText =
        "\u3057\u3085\u3063\u3071\u3064\uff01\u3057\u3093\u3053\u3046\uff01"
    private var textToSpeech: TextToSpeech? = null
    private var isTtsReady = false
    private var pendingText: String? = null

    override fun configureFlutterEngine(flutterEngine: FlutterEngine) {
        super.configureFlutterEngine(flutterEngine)

        if (textToSpeech == null) {
            textToSpeech = TextToSpeech(this, this)
        }

        MethodChannel(
            flutterEngine.dartExecutor.binaryMessenger,
            voiceChannelName,
        ).setMethodCallHandler { call, result ->
            when (call.method) {
                "speakDeparture" -> {
                    speakDeparture()
                    result.success(null)
                }

                "stopVoice" -> {
                    pendingText = null
                    textToSpeech?.stop()
                    result.success(null)
                }

                else -> result.notImplemented()
            }
        }
    }

    override fun onInit(status: Int) {
        if (status != TextToSpeech.SUCCESS) {
            isTtsReady = false
            return
        }

        val languageResult = textToSpeech?.setLanguage(Locale.forLanguageTag("ja-JP"))
        textToSpeech?.setSpeechRate(0.82f)
        textToSpeech?.setPitch(1.0f)

        isTtsReady =
            languageResult != TextToSpeech.LANG_MISSING_DATA &&
                languageResult != TextToSpeech.LANG_NOT_SUPPORTED

        if (isTtsReady && pendingText != null) {
            speakText(pendingText!!)
            pendingText = null
        }
    }

    private fun speakDeparture() {
        if (!isTtsReady) {
            pendingText = departureText
            return
        }

        speakText(departureText)
    }

    private fun speakText(text: String) {
        textToSpeech?.stop()
        textToSpeech?.speak(
            text,
            TextToSpeech.QUEUE_FLUSH,
            null,
            "departure_voice",
        )
    }

    override fun onDestroy() {
        textToSpeech?.stop()
        textToSpeech?.shutdown()
        textToSpeech = null
        super.onDestroy()
    }
}
