import 'dart:io';

import 'package:flutter/services.dart';

const MethodChannel _voiceChannel = MethodChannel('toddler_train_app/voice');

Future<void> prepareDepartureVoice() async {}

Future<void> speakDepartureVoice() async {
  if (!Platform.isAndroid) {
    return;
  }

  try {
    await _voiceChannel.invokeMethod<void>('speakDeparture');
  } catch (_) {
    // Keep gameplay responsive even if native TTS is unavailable.
  }
}

Future<void> stopDepartureVoice() async {
  if (!Platform.isAndroid) {
    return;
  }

  try {
    await _voiceChannel.invokeMethod<void>('stopVoice');
  } catch (_) {
    // No-op on platforms that do not expose the channel yet.
  }
}
