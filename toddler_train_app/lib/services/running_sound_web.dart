import 'dart:convert';
import 'dart:html' as html;
import 'dart:math' as math;
import 'dart:typed_data';

html.AudioElement? _audio;
bool _isPlaying = false;

Future<void> prepareRunningSound() async {
  _audio ??= html.AudioElement(_buildLoopWavDataUri())
    ..loop = true
    ..preload = 'auto'
    ..volume = 0.0;
}

Future<void> startRunningSound({double speedKmh = 35}) async {
  await prepareRunningSound();
  final audio = _audio;
  if (audio == null) {
    return;
  }

  _applySpeed(audio, speedKmh);

  if (_isPlaying) {
    return;
  }

  try {
    await audio.play();
    _isPlaying = true;
  } catch (_) {
    // Browser may reject audio until a user gesture; the next tap will retry.
  }
}

Future<void> updateRunningSoundSpeed(double speedKmh) async {
  final audio = _audio;
  if (audio == null) {
    return;
  }

  _applySpeed(audio, speedKmh);
}

Future<void> stopRunningSound() async {
  final audio = _audio;
  if (audio == null) {
    return;
  }

  audio.pause();
  audio.currentTime = 0;
  audio.volume = 0.0;
  _isPlaying = false;
}

void _applySpeed(html.AudioElement audio, double speedKmh) {
  final normalizedSpeed = speedKmh.clamp(0.0, 120.0) / 120.0;
  audio.playbackRate = 0.72 + normalizedSpeed * 1.18;
  audio.volume = speedKmh <= 1 ? 0.0 : (0.16 + normalizedSpeed * 0.20);
}

String _buildLoopWavDataUri() {
  const sampleRate = 22050;
  const durationSeconds = 2.0;
  final sampleCount = (sampleRate * durationSeconds).round();
  final samples = Int16List(sampleCount);
  final random = math.Random(7);

  for (var i = 0; i < sampleCount; i++) {
    final t = i / sampleRate;
    final cycle = t % 0.50;
    final sample = _railClick(cycle, 0.035, 840, random) +
        _railClick(cycle, 0.150, 520, random) +
        _railClick(cycle, 0.285, 760, random) +
        _railClick(cycle, 0.405, 470, random);
    samples[i] = (sample * 15000).clamp(-32768.0, 32767.0).round();
  }

  final bytes = BytesBuilder();
  _writeAscii(bytes, 'RIFF');
  _writeUint32(bytes, 36 + sampleCount * 2);
  _writeAscii(bytes, 'WAVE');
  _writeAscii(bytes, 'fmt ');
  _writeUint32(bytes, 16);
  _writeUint16(bytes, 1);
  _writeUint16(bytes, 1);
  _writeUint32(bytes, sampleRate);
  _writeUint32(bytes, sampleRate * 2);
  _writeUint16(bytes, 2);
  _writeUint16(bytes, 16);
  _writeAscii(bytes, 'data');
  _writeUint32(bytes, sampleCount * 2);

  for (final sample in samples) {
    _writeUint16(bytes, sample & 0xFFFF);
  }

  return 'data:audio/wav;base64,${base64Encode(bytes.toBytes())}';
}

double _railClick(
  double cycle,
  double start,
  double frequency,
  math.Random random,
) {
  final d = cycle - start;
  if (d < 0 || d > 0.075) {
    return 0;
  }

  final envelope = math.exp(-d * 58);
  final tone = math.sin(2 * math.pi * frequency * d);
  final grit = (random.nextDouble() * 2 - 1) * 0.28;
  return (tone * 0.78 + grit) * envelope;
}

void _writeAscii(BytesBuilder bytes, String value) {
  bytes.add(ascii.encode(value));
}

void _writeUint16(BytesBuilder bytes, int value) {
  bytes.add(<int>[value & 0xFF, (value >> 8) & 0xFF]);
}

void _writeUint32(BytesBuilder bytes, int value) {
  bytes.add(<int>[
    value & 0xFF,
    (value >> 8) & 0xFF,
    (value >> 16) & 0xFF,
    (value >> 24) & 0xFF,
  ]);
}
