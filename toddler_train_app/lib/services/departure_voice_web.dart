import 'dart:html' as html;

const String _departureText =
    '\u3057\u3085\u3063\u3071\u3064\uff01\u3057\u3093\u3053\u3046\uff01';
List<html.SpeechSynthesisVoice> _cachedVoices = <html.SpeechSynthesisVoice>[];

Future<void> prepareDepartureVoice() async {
  final speech = html.window.speechSynthesis;
  if (speech == null) {
    return;
  }

  _cachedVoices = speech.getVoices();
  if (_cachedVoices.isEmpty) {
    await Future<void>.delayed(const Duration(milliseconds: 350));
    _cachedVoices = speech.getVoices();
  }
}

Future<void> speakDepartureVoice() async {
  final speech = html.window.speechSynthesis;
  if (speech == null) {
    return;
  }

  speech.cancel();

  final voices = _cachedVoices.isNotEmpty ? _cachedVoices : speech.getVoices();

  final utterance = html.SpeechSynthesisUtterance(_departureText)
    ..lang = 'ja-JP'
    ..rate = 0.86
    ..pitch = 1.0
    ..volume = 1.0;

  for (final voice in voices) {
    final lang = voice.lang?.toLowerCase() ?? '';
    if (lang.startsWith('ja')) {
      utterance.voice = voice;
      break;
    }
  }

  speech.speak(utterance);
  speech.resume();
}

Future<void> stopDepartureVoice() async {
  html.window.speechSynthesis?.cancel();
}
