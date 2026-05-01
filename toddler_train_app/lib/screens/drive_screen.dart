import 'dart:async';
import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../models/train_type.dart';
import '../services/departure_voice.dart';
import '../services/running_sound.dart';
import '../widgets/app_design.dart';
import '../widgets/train_view.dart';

class DriveScreen extends StatefulWidget {
  const DriveScreen({
    super.key,
    required this.trainType,
  });

  final TrainType trainType;

  @override
  State<DriveScreen> createState() => _DriveScreenState();
}

class _DriveScreenState extends State<DriveScreen> {
  Timer? _movementTimer;
  Timer? _stationTimer;
  Timer? _stationChanceTimer;
  Timer? _hornTimer;
  Timer? _rewardTimer;

  double _travelDistance = 0;
  bool _isMoving = false;
  bool _stationChanceActive = false;
  bool _showHornBubble = false;
  bool _showRewardOverlay = false;
  int _stars = 0;
  String _statusMessage = '\u30dc\u30bf\u30f3\u3092 \u304a\u3057\u3066\u306d';

  @override
  void initState() {
    super.initState();
    unawaited(prepareDepartureVoice());
    unawaited(prepareRunningSound());

    _movementTimer = Timer.periodic(
      const Duration(milliseconds: 32),
      (_) {
        if (!_isMoving || !mounted) {
          return;
        }

        setState(() {
          _travelDistance = (_travelDistance + 5.5) % 4000;
        });
      },
    );

    _stationTimer = Timer.periodic(
      const Duration(seconds: 5),
      (_) => _startStationChance(),
    );
  }

  void _startMoving() {
    if (!_isMoving) {
      unawaited(speakDepartureVoice());
    }

    unawaited(startRunningSound(speedKmh: 42));

    setState(() {
      _isMoving = true;
      _statusMessage = _stationChanceActive
          ? '\u3048\u304d\u304c \u3061\u304b\u3044\u3088\uff01'
          : '\u30ac\u30bf\u30f3\u30b4\u30c8\u30f3\u266a';
    });
  }

  void _stopMoving() {
    final bool earnedStar = _isMoving && _stationChanceActive;

    unawaited(stopRunningSound());

    setState(() {
      _isMoving = false;

      if (earnedStar) {
        _stars += 1;
        _stationChanceActive = false;
        _statusMessage =
            '\u3048\u304d\u306b \u3068\u307e\u308c\u305f\uff01 \u2605+1';
        _showRewardOverlay = true;
      } else {
        _statusMessage =
            '\u3074\u305f\u3063\u3068 \u3068\u307e\u3063\u305f\u3088';
      }
    });

    if (earnedStar) {
      _rewardTimer?.cancel();
      _rewardTimer = Timer(const Duration(milliseconds: 1800), () {
        if (!mounted) {
          return;
        }
        setState(() {
          _showRewardOverlay = false;
        });
      });
    }
  }

  void _playHorn() {
    _hornTimer?.cancel();

    setState(() {
      _showHornBubble = true;
    });

    _hornTimer = Timer(const Duration(milliseconds: 1200), () {
      if (!mounted) {
        return;
      }

      setState(() {
        _showHornBubble = false;
      });
    });
  }

  void _startStationChance() {
    if (!mounted) {
      return;
    }

    _stationChanceTimer?.cancel();

    setState(() {
      _stationChanceActive = true;
      _statusMessage = '\u3048\u304d\u304c \u3061\u304b\u3044\u3088\uff01';
    });

    _stationChanceTimer = Timer(const Duration(seconds: 2), () {
      if (!mounted) {
        return;
      }

      setState(() {
        if (_stationChanceActive) {
          _stationChanceActive = false;
          _statusMessage = _isMoving
              ? '\u307e\u305f \u3059\u3059\u3082\u3046\uff01'
              : '\u30dc\u30bf\u30f3\u3092 \u304a\u3057\u3066\u306d';
        }
      });
    });
  }

  @override
  void dispose() {
    _movementTimer?.cancel();
    _stationTimer?.cancel();
    _stationChanceTimer?.cancel();
    _hornTimer?.cancel();
    _rewardTimer?.cancel();
    unawaited(stopDepartureVoice());
    unawaited(stopRunningSound());
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Container(
        decoration: const BoxDecoration(
          gradient: LinearGradient(
            begin: Alignment.topCenter,
            end: Alignment.bottomCenter,
            colors: <Color>[
              Color(0xFF9BD4F5),
              TrainAppPalette.sky,
              TrainAppPalette.peach,
              Color(0xFF7FCB6E),
              Color(0xFF4FA357),
            ],
            stops: <double>[0.0, 0.48, 0.66, 0.66, 1.0],
          ),
        ),
        child: Stack(
          children: <Widget>[
            Positioned(
              top: 78,
              right: 26,
              child: Container(
                width: 76,
                height: 76,
                decoration: BoxDecoration(
                  color: const Color(0xFFFFD25A),
                  shape: BoxShape.circle,
                  boxShadow: <BoxShadow>[
                    BoxShadow(
                      color: const Color(0xFFFFD25A).withOpacity(0.60),
                      blurRadius: 36,
                    ),
                  ],
                ),
              ),
            ),
            const Positioned(
              top: 132,
              left: 34,
              child: _SkyCloud(width: 76),
            ),
            SafeArea(
              child: Padding(
                padding: const EdgeInsets.fromLTRB(14, 12, 14, 20),
                child: Column(
                  children: <Widget>[
                    Row(
                      children: <Widget>[
                        Expanded(
                          child: _StarRibbon(stars: _stars),
                        ),
                        const SizedBox(width: 12),
                        CircleIconChip(
                          icon: Icons.arrow_back_rounded,
                          size: 46,
                          foregroundColor: TrainAppPalette.navySoft,
                          onTap: () => Navigator.of(context).pop(),
                        ),
                      ],
                    ),
                    const SizedBox(height: 10),
                    AnimatedContainer(
                      duration: const Duration(milliseconds: 180),
                      curve: Curves.easeOut,
                      padding: const EdgeInsets.symmetric(
                        horizontal: 18,
                        vertical: 12,
                      ),
                      decoration: BoxDecoration(
                        color: _stationChanceActive
                            ? Colors.white
                            : Colors.white.withOpacity(0.90),
                        borderRadius: BorderRadius.circular(24),
                        boxShadow: <BoxShadow>[
                          BoxShadow(
                            color: (_stationChanceActive
                                    ? TrainAppPalette.red
                                    : Colors.black)
                                .withOpacity(0.16),
                            blurRadius: 14,
                            offset: const Offset(0, 6),
                          ),
                        ],
                      ),
                      child: Row(
                        mainAxisAlignment: MainAxisAlignment.center,
                        children: <Widget>[
                          Icon(
                            _stationChanceActive
                                ? Icons.place_rounded
                                : Icons.chat_bubble_rounded,
                            color: _stationChanceActive
                                ? TrainAppPalette.red
                                : TrainAppPalette.navySoft,
                            size: 24,
                          ),
                          const SizedBox(width: 8),
                          Flexible(
                            child: Text(
                              _statusMessage,
                              textAlign: TextAlign.center,
                              style: TextStyle(
                                fontSize: 22,
                                fontWeight: FontWeight.w900,
                                color: _stationChanceActive
                                    ? TrainAppPalette.red
                                    : TrainAppPalette.navy,
                              ),
                            ),
                          ),
                        ],
                      ),
                    ),
                    const SizedBox(height: 10),
                    Align(
                      alignment: Alignment.centerLeft,
                      child: RoundedPanel(
                        color: Colors.white.withOpacity(0.88),
                        radius: 20,
                        padding: const EdgeInsets.symmetric(
                          horizontal: 14,
                          vertical: 9,
                        ),
                        child: Text(
                          widget.trainType.label,
                          style: const TextStyle(
                            color: TrainAppPalette.navy,
                            fontSize: 18,
                            fontWeight: FontWeight.w900,
                          ),
                        ),
                      ),
                    ),
                    const SizedBox(height: 12),
                    Expanded(
                      child: Stack(
                        children: <Widget>[
                          Positioned.fill(
                            child: DecoratedBox(
                              decoration: BoxDecoration(
                                borderRadius: BorderRadius.circular(34),
                                boxShadow: <BoxShadow>[
                                  BoxShadow(
                                    color: Colors.black.withOpacity(0.14),
                                    blurRadius: 20,
                                    offset: const Offset(0, 10),
                                  ),
                                ],
                              ),
                              child: TrainView(
                                trainType: widget.trainType,
                                travelDistance: _travelDistance,
                                highlightStation: _stationChanceActive,
                                showHornBubble: _showHornBubble,
                              ),
                            ),
                          ),
                          if (_showRewardOverlay)
                            const Positioned.fill(
                              child: _RewardOverlay(),
                            ),
                        ],
                      ),
                    ),
                    const SizedBox(height: 14),
                    const Text(
                      '\u3048\u304d\u304c \u3061\u304b\u3044\u3068\u304d\u306b \u3068\u307e\u308b\u3068 '
                      '\u307b\u3057\u304c \u3075\u3048\u308b\u3088',
                      textAlign: TextAlign.center,
                      style: TextStyle(
                        fontSize: 20,
                        fontWeight: FontWeight.w800,
                        color: TrainAppPalette.navy,
                      ),
                    ),
                    const SizedBox(height: 16),
                    Row(
                      children: <Widget>[
                        Expanded(
                          child: _DriveActionButton(
                            label: '\u3059\u3059\u3080',
                            icon: Icons.play_arrow_rounded,
                            color: TrainAppPalette.green,
                            shadowColor: TrainAppPalette.greenShadow,
                            onPressed: _startMoving,
                          ),
                        ),
                        const SizedBox(width: 10),
                        Expanded(
                          child: _DriveActionButton(
                            label: '\u306a\u3089\u3059',
                            icon: Icons.campaign_rounded,
                            color: TrainAppPalette.amber,
                            shadowColor: TrainAppPalette.amberShadow,
                            onPressed: _playHorn,
                          ),
                        ),
                        const SizedBox(width: 10),
                        Expanded(
                          child: _DriveActionButton(
                            label: '\u3068\u307e\u308b',
                            icon: Icons.pause_rounded,
                            color: TrainAppPalette.red,
                            shadowColor: TrainAppPalette.redShadow,
                            onPressed: _stopMoving,
                          ),
                        ),
                      ],
                    ),
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _DriveActionButton extends StatelessWidget {
  const _DriveActionButton({
    required this.label,
    required this.icon,
    required this.color,
    required this.shadowColor,
    required this.onPressed,
  });

  final String label;
  final IconData icon;
  final Color color;
  final Color shadowColor;
  final VoidCallback onPressed;

  @override
  Widget build(BuildContext context) {
    return Container(
      height: 106,
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(28),
        boxShadow: <BoxShadow>[
          BoxShadow(
            color: shadowColor.withOpacity(0.32),
            blurRadius: 18,
            offset: const Offset(0, 9),
          ),
        ],
      ),
      child: Material(
        color: color,
        borderRadius: BorderRadius.circular(28),
        child: InkWell(
          onTap: onPressed,
          borderRadius: BorderRadius.circular(28),
          child: Padding(
            padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 12),
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: <Widget>[
                Icon(icon, size: 34, color: Colors.white),
                const SizedBox(height: 4),
                FittedBox(
                  fit: BoxFit.scaleDown,
                  child: Text(
                    label,
                    style: const TextStyle(
                      color: Colors.white,
                      fontSize: 24,
                      fontWeight: FontWeight.w900,
                    ),
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

class _StarRibbon extends StatelessWidget {
  const _StarRibbon({required this.stars});

  final int stars;

  @override
  Widget build(BuildContext context) {
    return RoundedPanel(
      color: Colors.white.withOpacity(0.88),
      radius: 24,
      padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
      child: Row(
        children: <Widget>[
          Row(
            children: List<Widget>.generate(5, (int index) {
              final bool on = index < math.min(stars, 5);
              return Padding(
                padding: EdgeInsets.only(right: index == 4 ? 0 : 3),
                child: Icon(
                  Icons.star_rounded,
                  color: on ? const Color(0xFFFFC83D) : const Color(0xFFE6E1D2),
                  size: 22,
                ),
              );
            }),
          ),
          const SizedBox(width: 10),
          Text(
            '\u2605 $stars',
            style: const TextStyle(
              color: TrainAppPalette.navy,
              fontSize: 22,
              fontWeight: FontWeight.w900,
            ),
          ),
        ],
      ),
    );
  }
}

class _RewardOverlay extends StatelessWidget {
  const _RewardOverlay();

  @override
  Widget build(BuildContext context) {
    return Container(
      decoration: BoxDecoration(
        color: const Color(0xFF0E1824).withOpacity(0.22),
        borderRadius: BorderRadius.circular(30),
      ),
      child: Center(
        child: RoundedPanel(
          radius: 28,
          color: Colors.white,
          padding: const EdgeInsets.fromLTRB(24, 20, 24, 20),
          shadows: raisedShadow(
            TrainAppPalette.redShadow,
            offsetY: 10,
            blur: 24,
            opacity: 0.22,
          ),
          child: const Column(
            mainAxisSize: MainAxisSize.min,
            children: <Widget>[
              Icon(
                Icons.star_rounded,
                color: Color(0xFFFFC83D),
                size: 42,
              ),
              SizedBox(height: 8),
              Text(
                '\u3048\u304d\u306b \u3068\u307e\u308c\u305f\uff01',
                textAlign: TextAlign.center,
                style: TextStyle(
                  color: TrainAppPalette.navy,
                  fontSize: 26,
                  fontWeight: FontWeight.w900,
                ),
              ),
              SizedBox(height: 6),
              Text(
                '\u307b\u3057 \u30b2\u30c3\u30c8\uff01',
                style: TextStyle(
                  color: TrainAppPalette.red,
                  fontSize: 20,
                  fontWeight: FontWeight.w900,
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _SkyCloud extends StatelessWidget {
  const _SkyCloud({required this.width});

  final double width;

  @override
  Widget build(BuildContext context) {
    final double height = width * 0.42;
    return SizedBox(
      width: width,
      height: height,
      child: Stack(
        children: <Widget>[
          Positioned(
            left: 0,
            bottom: 0,
            child: _bubble(width * 0.30, height * 0.65),
          ),
          Positioned(
            left: width * 0.20,
            top: 0,
            child: _bubble(width * 0.40, height * 0.74),
          ),
          Positioned(
            right: 0,
            bottom: height * 0.08,
            child: _bubble(width * 0.34, height * 0.58),
          ),
        ],
      ),
    );
  }

  Widget _bubble(double w, double h) {
    return Container(
      width: w,
      height: h,
      decoration: BoxDecoration(
        color: Colors.white.withOpacity(0.96),
        borderRadius: BorderRadius.circular(h),
      ),
    );
  }
}
