package com.example.toddler_train_app

import android.media.AudioAttributes
import android.media.AudioFormat
import android.media.AudioTrack
import android.speech.tts.TextToSpeech
import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.MethodChannel
import java.util.Locale
import kotlin.math.PI
import kotlin.math.exp
import kotlin.math.sin

class MainActivity : FlutterActivity(), TextToSpeech.OnInitListener {
    private val voiceChannelName = "toddler_train_app/voice"
    private val runningSoundChannelName = "toddler_train_app/running_sound"
    private val departureText =
        "\u3057\u3085\u3063\u3071\u3064\uff01\u3057\u3093\u3053\u3046\uff01"
    private var textToSpeech: TextToSpeech? = null
    private var isTtsReady = false
    private var pendingText: String? = null
    @Volatile private var isRunningSoundPlaying = false
    @Volatile private var runningSoundSpeedKmh = 35.0
    private var runningSoundThread: Thread? = null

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

        MethodChannel(
            flutterEngine.dartExecutor.binaryMessenger,
            runningSoundChannelName,
        ).setMethodCallHandler { call, result ->
            when (call.method) {
                "startRunningSound" -> {
                    val speedKmh = call.argument<Double>("speedKmh") ?: 35.0
                    startRunningSound(speedKmh)
                    result.success(null)
                }

                "updateRunningSoundSpeed" -> {
                    runningSoundSpeedKmh =
                        call.argument<Double>("speedKmh") ?: runningSoundSpeedKmh
                    result.success(null)
                }

                "stopRunningSound" -> {
                    stopRunningSound()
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

    private fun startRunningSound(speedKmh: Double) {
        runningSoundSpeedKmh = speedKmh
        if (isRunningSoundPlaying) {
            return
        }

        isRunningSoundPlaying = true
        runningSoundThread =
            Thread {
                runRunningSoundLoop()
            }.apply {
                name = "running_sound_loop"
                isDaemon = true
                start()
            }
    }

    private fun stopRunningSound() {
        isRunningSoundPlaying = false
        runningSoundThread?.interrupt()
        runningSoundThread = null
    }

    private fun runRunningSoundLoop() {
        val sampleRate = 22050
        val bufferSize =
            AudioTrack.getMinBufferSize(
                sampleRate,
                AudioFormat.CHANNEL_OUT_MONO,
                AudioFormat.ENCODING_PCM_16BIT,
            ).coerceAtLeast(4096)
        val audioTrack =
            AudioTrack.Builder()
                .setAudioAttributes(
                    AudioAttributes.Builder()
                        .setUsage(AudioAttributes.USAGE_GAME)
                        .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION)
                        .build(),
                )
                .setAudioFormat(
                    AudioFormat.Builder()
                        .setEncoding(AudioFormat.ENCODING_PCM_16BIT)
                        .setSampleRate(sampleRate)
                        .setChannelMask(AudioFormat.CHANNEL_OUT_MONO)
                        .build(),
                )
                .setBufferSizeInBytes(bufferSize * 2)
                .setTransferMode(AudioTrack.MODE_STREAM)
                .build()
        val buffer = ShortArray(bufferSize / 2)
        var sampleCursor = 0L

        try {
            audioTrack.setVolume(0.26f)
            audioTrack.play()

            while (isRunningSoundPlaying && !Thread.currentThread().isInterrupted) {
                val cycleSeconds = runningCycleSeconds()

                for (index in buffer.indices) {
                    val seconds = sampleCursor.toDouble() / sampleRate
                    val cycle = seconds % cycleSeconds
                    val sample =
                        railClick(cycle, 0.02, 760.0, cycleSeconds) +
                            railClick(cycle, 0.13, 500.0, cycleSeconds) +
                            railClick(cycle, cycleSeconds * 0.52, 720.0, cycleSeconds) +
                            railClick(
                                cycle,
                                cycleSeconds * 0.52 + 0.11,
                                460.0,
                                cycleSeconds,
                            )

                    buffer[index] =
                        (sample * 9000.0)
                            .toInt()
                            .coerceIn(Short.MIN_VALUE.toInt(), Short.MAX_VALUE.toInt())
                            .toShort()
                    sampleCursor++
                }

                audioTrack.write(buffer, 0, buffer.size)
            }
        } finally {
            try {
                audioTrack.stop()
            } catch (_: IllegalStateException) {
                // Already stopped.
            }
            audioTrack.release()
        }
    }

    private fun runningCycleSeconds(): Double {
        val normalized = (runningSoundSpeedKmh / 120.0).coerceIn(0.0, 1.0)
        return 0.95 - normalized * 0.45
    }

    private fun railClick(
        cycle: Double,
        start: Double,
        frequency: Double,
        cycleSeconds: Double,
    ): Double {
        val d = cycle - start
        if (d < 0.0 || d > 0.065 || start >= cycleSeconds) {
            return 0.0
        }

        val envelope = exp(-d * 62.0)
        return sin(2.0 * PI * frequency * d) * envelope
    }

    override fun onDestroy() {
        stopRunningSound()
        textToSpeech?.stop()
        textToSpeech?.shutdown()
        textToSpeech = null
        super.onDestroy()
    }
}
