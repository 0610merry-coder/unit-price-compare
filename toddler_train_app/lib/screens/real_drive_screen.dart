import 'dart:async';
import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../models/train_type.dart';
import '../services/departure_voice.dart';
import '../services/running_sound.dart';
import '../standalone_train_simulator_main.dart' as simulator;

class RealDriveScreen extends StatefulWidget {
  const RealDriveScreen({
    super.key,
    required this.trainType,
  });

  final TrainType trainType;

  @override
  State<RealDriveScreen> createState() => _RealDriveScreenState();
}

class _RealDriveScreenState extends State<RealDriveScreen>
    with SingleTickerProviderStateMixin {
  static const double _stationDistanceMeters = 420;
  static const List<String> _stationNames = <String>[
    'さくらだい',
    'みどりかわ',
    'ひかりおか',
    'そらみなと',
    'にじのもり',
    'ほしのはら',
  ];

  late final AnimationController _controller;
  Duration _lastFrame = Duration.zero;

  double _speedKmh = 0;
  double _worldOffset = 0;
  double _progress = 0;
  double _distanceToStation = _stationDistanceMeters;
  int _notch = 0;
  int _nextStationIndex = 0;
  bool _isStationMode = true;
  bool _runningSoundOn = false;

  String get _notchLabel {
    if (_notch < 0) {
      return 'B${-_notch}';
    }
    if (_notch > 0) {
      return 'P$_notch';
    }
    return 'N';
  }

  String get _nextStationName =>
      _stationNames[_nextStationIndex % _stationNames.length];

  int get _distanceToStationMeters =>
      _distanceToStation.clamp(0.0, _stationDistanceMeters).round();

  bool get _effectiveStationMode {
    if (_isStationMode && _speedKmh < 24) {
      return true;
    }
    return _distanceToStation < 70 && _speedKmh < 32;
  }

  @override
  void initState() {
    super.initState();
    unawaited(prepareDepartureVoice());
    unawaited(prepareRunningSound());
    _controller = AnimationController(
      vsync: this,
      duration: const Duration(days: 1),
    )..addListener(_tick);
    unawaited(_controller.repeat());
  }

  void _tick() {
    if (!mounted) {
      return;
    }

    final Duration elapsed = _controller.lastElapsedDuration ?? Duration.zero;
    final double dt =
        (elapsed - _lastFrame).inMicroseconds.clamp(0, 80000) / 1000000;
    _lastFrame = elapsed;

    if (dt <= 0) {
      return;
    }

    setState(() {
      final double acceleration = _notch > 0 ? _notch * 1.15 : 0;
      final double braking = _notch < 0 ? -_notch * 2.4 : 0;
      final double rollingResistance = _speedKmh > 0 ? 0.22 : 0;

      _speedKmh =
          (_speedKmh + (acceleration - braking - rollingResistance) * dt)
              .clamp(0.0, 120.0)
              .toDouble();

      final double normalizedSpeed = _speedKmh / 120.0;
      final double metersPerSecond = _speedKmh / 3.6;
      _worldOffset += normalizedSpeed * dt * 7.2;
      _distanceToStation -= metersPerSecond * dt;

      if (_distanceToStation <= -80 ||
          (_distanceToStation <= 0 && _speedKmh < 8)) {
        _nextStationIndex = (_nextStationIndex + 1) % _stationNames.length;
        _distanceToStation += _stationDistanceMeters;
        _isStationMode = _speedKmh < 18;
      }

      _progress = (1 -
              (_distanceToStation.clamp(0.0, _stationDistanceMeters) /
                  _stationDistanceMeters))
          .clamp(0.0, 1.0)
          .toDouble();

      if (_isStationMode && _speedKmh > 24) {
        _isStationMode = false;
      }
    });

    _syncRunningSound();
  }

  void _syncRunningSound() {
    final bool shouldPlay = _speedKmh > 2 || _notch > 0;
    final double soundSpeed = math.max(_speedKmh, 18.0);

    if (shouldPlay && _runningSoundOn) {
      unawaited(updateRunningSoundSpeed(soundSpeed));
    } else if (shouldPlay) {
      _runningSoundOn = true;
      unawaited(startRunningSound(speedKmh: soundSpeed));
    } else if (_runningSoundOn) {
      _runningSoundOn = false;
      unawaited(stopRunningSound());
    }
  }

  void _powerUp() {
    final bool shouldSpeakDeparture = _speedKmh < 1 && _notch <= 0;

    setState(() {
      _notch = (_notch + 1).clamp(1, 5);
      _speedKmh = (_speedKmh + 3.0).clamp(0.0, 120.0).toDouble();
      if (_speedKmh > 24) {
        _isStationMode = false;
      }
    });

    if (shouldSpeakDeparture) {
      unawaited(speakDepartureVoice());
    }

    _runningSoundOn = true;
    unawaited(startRunningSound(speedKmh: math.max(_speedKmh, 18.0)));
  }

  void _brakeUp() {
    setState(() {
      _notch = (_notch - 1).clamp(-7, -1);
      _speedKmh = (_speedKmh - 4.0).clamp(0.0, 120.0).toDouble();
    });

    _syncRunningSound();
  }

  void _release() {
    setState(() {
      _notch = 0;
    });
  }

  void _setStationMode(bool value) {
    setState(() {
      _isStationMode = value && _speedKmh < 24;
    });
  }

  @override
  void dispose() {
    _controller
      ..removeListener(_tick)
      ..dispose();
    unawaited(stopDepartureVoice());
    unawaited(stopRunningSound());
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xFF05070B),
      body: SafeArea(
        child: LayoutBuilder(
          builder: (BuildContext context, BoxConstraints viewport) {
            final bool portraitPreview = viewport.maxHeight > viewport.maxWidth;
            final Widget simulatorSurface = _buildSimulatorSurface();

            if (portraitPreview) {
              return SizedBox.expand(child: simulatorSurface);
            }

            return Center(
              child: AspectRatio(
                aspectRatio: 16 / 9,
                child: simulatorSurface,
              ),
            );
          },
        ),
      ),
    );
  }

  Widget _buildSimulatorSurface() {
    return ClipRect(
      child: DecoratedBox(
        decoration: const BoxDecoration(color: Color(0xFF05070B)),
        child: LayoutBuilder(
          builder: (BuildContext context, BoxConstraints constraints) {
            final bool portraitSurface =
                constraints.maxHeight > constraints.maxWidth;
            final double cabRatio = portraitSurface ? 0.20 : 0.30;
            final double cabMax = portraitSurface ? 210.0 : 168.0;
            final double cabHeight =
                (constraints.maxHeight * cabRatio).clamp(96.0, cabMax);
            final double gaugeSize =
                (cabHeight * 0.76).clamp(64.0, 142.0).toDouble();
            final bool compact =
                constraints.maxHeight < 360 || constraints.maxWidth < 760;
            final double controlsScale = compact ? 0.78 : 1.0;

            return Stack(
              children: <Widget>[
                Positioned.fill(
                  child: CustomPaint(
                    painter: simulator.RailwayBackgroundPainter(
                      speedKmh: _speedKmh,
                      worldOffset: _worldOffset,
                      isStationMode: _effectiveStationMode,
                    ),
                  ),
                ),
                Positioned.fill(
                  child: simulator.SimulatorHud(
                    speedKmh: _speedKmh,
                    speedLimit: 75,
                    currentNotch: _notchLabel,
                    progress: _progress,
                    nextStationName: _nextStationName,
                    nextStationDistanceMeters: _distanceToStationMeters,
                    isStationMode: _effectiveStationMode,
                    onStationModeChanged: _setStationMode,
                    cabHeight: cabHeight,
                    portraitLayout: portraitSurface,
                  ),
                ),
                Positioned(
                  left: 0,
                  right: 0,
                  bottom: 0,
                  height: cabHeight,
                  child: CustomPaint(
                    painter: simulator.TrainCabPainter(
                      speedKmh: _speedKmh,
                      notchLabel: _notchLabel,
                      isStationMode: _effectiveStationMode,
                      compactLayout: portraitSurface,
                    ),
                  ),
                ),
                Positioned(
                  left: compact ? 18 : 52,
                  bottom: compact ? 12 : 30,
                  width: gaugeSize,
                  height: gaugeSize,
                  child: CustomPaint(
                    painter: simulator.SpeedGaugePainter(
                      speedKmh: _speedKmh,
                      speedLimit: 75,
                    ),
                  ),
                ),
                Positioned(
                  right: compact ? 10 : 34,
                  bottom: compact ? 10 : 28,
                  child: Transform.scale(
                    scale: controlsScale,
                    alignment: Alignment.bottomRight,
                    child: simulator.ControlButtons(
                      onPower: _powerUp,
                      onBrake: _brakeUp,
                      onRelease: _release,
                    ),
                  ),
                ),
                if (portraitSurface)
                  Positioned(
                    left: 10,
                    top: 10,
                    child: _BackButton(
                      onPressed: () => Navigator.of(context).pop(),
                    ),
                  ),
              ],
            );
          },
        ),
      ),
    );
  }
}

class _BackButton extends StatelessWidget {
  const _BackButton({
    required this.onPressed,
  });

  final VoidCallback onPressed;

  @override
  Widget build(BuildContext context) {
    return Material(
      color: Colors.black.withOpacity(0.45),
      shape: const CircleBorder(),
      child: InkWell(
        customBorder: const CircleBorder(),
        onTap: onPressed,
        child: const SizedBox(
          width: 42,
          height: 42,
          child: Icon(
            Icons.arrow_back_rounded,
            color: Colors.white,
            size: 26,
          ),
        ),
      ),
    );
  }
}
