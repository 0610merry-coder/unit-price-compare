import 'package:flutter/services.dart';

const MethodChannel _runningSoundChannel =
    MethodChannel('toddler_train_app/running_sound');

Future<void> prepareRunningSound() async {}

Future<void> startRunningSound({double speedKmh = 35}) async {
  try {
    await _runningSoundChannel.invokeMethod<void>(
      'startRunningSound',
      <String, double>{'speedKmh': speedKmh},
    );
  } catch (_) {
    // Keep gameplay responsive even if native audio is unavailable.
  }
}

Future<void> updateRunningSoundSpeed(double speedKmh) async {
  try {
    await _runningSoundChannel.invokeMethod<void>(
      'updateRunningSoundSpeed',
      <String, double>{'speedKmh': speedKmh},
    );
  } catch (_) {
    // No-op on platforms that do not expose the channel yet.
  }
}

Future<void> stopRunningSound() async {
  try {
    await _runningSoundChannel.invokeMethod<void>('stopRunningSound');
  } catch (_) {
    // No-op on platforms that do not expose the channel yet.
  }
}
