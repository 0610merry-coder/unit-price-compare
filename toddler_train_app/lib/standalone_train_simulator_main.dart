import 'dart:async';
import 'dart:math' as math;

import 'package:flutter/material.dart';

void main() {
  runApp(const TrainSimulatorApp());
}

class TrainSimulatorApp extends StatelessWidget {
  const TrainSimulatorApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: '運転シミュレーター検証',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(
          seedColor: const Color(0xFFFF9F2E),
          brightness: Brightness.dark,
        ),
        useMaterial3: false,
        fontFamily: 'sans',
      ),
      home: const TrainSimulatorScreen(),
    );
  }
}

class TrainSimulatorScreen extends StatefulWidget {
  const TrainSimulatorScreen({super.key});

  @override
  State<TrainSimulatorScreen> createState() => _TrainSimulatorScreenState();
}

class _TrainSimulatorScreenState extends State<TrainSimulatorScreen>
    with SingleTickerProviderStateMixin {
  late final AnimationController _controller;
  Duration _lastFrame = Duration.zero;

  double _speedKmh = 0;
  double _worldOffset = 0;
  double _progress = 0;
  int _notch = 0;
  bool _isStationMode = true;

  String get _notchLabel {
    if (_notch < 0) {
      return 'B${-_notch}';
    }
    if (_notch > 0) {
      return 'P$_notch';
    }
    return 'N';
  }

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(
      vsync: this,
      duration: const Duration(days: 1),
    )..addListener(_tick);
    unawaited(_controller.repeat());
  }

  void _tick() {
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
      _worldOffset += normalizedSpeed * dt * 7.2;
      _progress = (_progress + _speedKmh * dt / 32000).clamp(0.0, 1.0);

      if (_isStationMode && _speedKmh > 24) {
        _isStationMode = false;
      }
    });
  }

  void _powerUp() {
    setState(() {
      _notch = (_notch + 1).clamp(1, 5);
      _speedKmh = (_speedKmh + 3.0).clamp(0.0, 120.0).toDouble();
    });
  }

  void _brakeUp() {
    setState(() {
      _notch = (_notch - 1).clamp(-7, -1);
      _speedKmh = (_speedKmh - 4.0).clamp(0.0, 120.0).toDouble();
    });
  }

  void _release() {
    setState(() {
      _notch = 0;
    });
  }

  void _setStationMode(bool value) {
    setState(() {
      _isStationMode = value;
    });
  }

  @override
  void dispose() {
    _controller
      ..removeListener(_tick)
      ..dispose();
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
            final Widget simulator = _buildSimulatorSurface();

            if (portraitPreview) {
              return SizedBox.expand(child: simulator);
            }

            return Center(
              child: AspectRatio(
                aspectRatio: 16 / 9,
                child: simulator,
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
                    painter: RailwayBackgroundPainter(
                      speedKmh: _speedKmh,
                      worldOffset: _worldOffset,
                      isStationMode: _isStationMode,
                    ),
                  ),
                ),
                Positioned.fill(
                  child: SimulatorHud(
                    speedKmh: _speedKmh,
                    speedLimit: 75,
                    currentNotch: _notchLabel,
                    progress: _progress,
                    isStationMode: _isStationMode,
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
                    painter: TrainCabPainter(
                      speedKmh: _speedKmh,
                      notchLabel: _notchLabel,
                      isStationMode: _isStationMode,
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
                    painter: SpeedGaugePainter(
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
                    child: ControlButtons(
                      onPower: _powerUp,
                      onBrake: _brakeUp,
                      onRelease: _release,
                    ),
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

class RailwayBackgroundPainter extends CustomPainter {
  const RailwayBackgroundPainter({
    required this.speedKmh,
    required this.worldOffset,
    required this.isStationMode,
  });

  final double speedKmh;
  final double worldOffset;
  final bool isStationMode;

  @override
  void paint(Canvas canvas, Size size) {
    final Offset vanishingPoint = Offset(size.width * 0.5, size.height * 0.34);
    final double cabTop = size.height * 0.70;
    final bool showStation = isStationMode && speedKmh < 24;

    _drawSky(canvas, size);
    _drawCityLayer(
      canvas,
      size,
      baseY: size.height * 0.44,
      minHeight: size.height * 0.08,
      maxHeight: size.height * 0.22,
      offsetRate: 0.08,
      colorA: const Color(0xFF1D3150),
      colorB: const Color(0xFF294467),
      count: 18,
    );
    _drawCityLayer(
      canvas,
      size,
      baseY: size.height * 0.54,
      minHeight: size.height * 0.15,
      maxHeight: size.height * 0.34,
      offsetRate: 0.20,
      colorA: const Color(0xFF263B5A),
      colorB: const Color(0xFF3B587E),
      count: 13,
    );
    _drawNearBuildings(canvas, size, cabTop);

    if (showStation) {
      _drawStationStructure(canvas, size, vanishingPoint, cabTop);
    } else {
      _drawSoundBarriers(canvas, size, vanishingPoint, cabTop);
    }

    _drawElevatedGuideway(canvas, size, vanishingPoint, cabTop);
    _drawRails(canvas, size, vanishingPoint, cabTop);
    _drawSleepers(canvas, size, vanishingPoint, cabTop);
    _drawCatenary(canvas, size, vanishingPoint, cabTop);

    if (showStation) {
      _drawStationPlatform(canvas, size, vanishingPoint, cabTop);
    }

    _drawFrontGlassReflection(canvas, size);
  }

  void _drawSky(Canvas canvas, Size size) {
    final Paint skyPaint = Paint()
      ..shader = const LinearGradient(
        begin: Alignment.topCenter,
        end: Alignment.bottomCenter,
        colors: <Color>[
          Color(0xFF07111F),
          Color(0xFF0B1D33),
          Color(0xFF122A3E),
        ],
      ).createShader(Offset.zero & size);
    canvas.drawRect(Offset.zero & size, skyPaint);

    final Paint hazePaint = Paint()
      ..shader = RadialGradient(
        center: const Alignment(0, -0.26),
        radius: 0.78,
        colors: <Color>[
          const Color(0xFF3A8CC0).withOpacity(0.32),
          Colors.transparent,
        ],
      ).createShader(Offset.zero & size);
    canvas.drawRect(Offset.zero & size, hazePaint);
  }

  void _drawCityLayer(
    Canvas canvas,
    Size size, {
    required double baseY,
    required double minHeight,
    required double maxHeight,
    required double offsetRate,
    required Color colorA,
    required Color colorB,
    required int count,
  }) {
    final double unit = size.width / count;
    final double shift = (worldOffset * size.width * offsetRate) % unit;

    for (int i = -2; i < count + 3; i++) {
      final double width = unit * (0.72 + (i % 3) * 0.16);
      final double height =
          minHeight + (maxHeight - minHeight) * ((i * 37) % 100) / 100;
      final double x = i * unit - shift;
      final Rect rect = Rect.fromLTWH(x, baseY - height, width, height);
      final Paint paint = Paint()..color = i.isEven ? colorA : colorB;

      canvas.drawRect(rect, paint);
      _drawBuildingWindows(canvas, rect, opacity: 0.25);
    }
  }

  void _drawNearBuildings(Canvas canvas, Size size, double cabTop) {
    final double layerOffset = (worldOffset * size.width * 0.55) % 180;
    final Paint shadowPaint = Paint()..color = const Color(0xFF101827);

    for (int side = 0; side < 2; side++) {
      for (int i = 0; i < 5; i++) {
        final double width = 72 + i * 11;
        final double height = size.height * (0.28 + (i % 3) * 0.08);
        final double rawX = i * 180 - layerOffset;
        final double x =
            side == 0 ? -40 + rawX : size.width - rawX - width + 40;
        final Rect rect = Rect.fromLTWH(
          x,
          cabTop - height + 18,
          width,
          height,
        );

        canvas.drawRect(rect, shadowPaint);
        _drawBuildingWindows(canvas, rect, opacity: 0.18);
      }
    }
  }

  void _drawBuildingWindows(
    Canvas canvas,
    Rect rect, {
    required double opacity,
  }) {
    final Paint windowPaint = Paint()
      ..color = const Color(0xFF8BD7FF).withOpacity(opacity);
    for (double y = rect.top + 10; y < rect.bottom - 8; y += 17) {
      for (double x = rect.left + 9; x < rect.right - 8; x += 18) {
        canvas.drawRect(Rect.fromLTWH(x, y, 7, 4), windowPaint);
      }
    }
  }

  void _drawElevatedGuideway(
    Canvas canvas,
    Size size,
    Offset vp,
    double cabTop,
  ) {
    final Path deck = Path()
      ..moveTo(vp.dx - 38, vp.dy + 14)
      ..lineTo(vp.dx + 38, vp.dy + 14)
      ..lineTo(size.width * 0.76, cabTop + 34)
      ..lineTo(size.width * 0.24, cabTop + 34)
      ..close();

    canvas.drawPath(
      deck,
      Paint()
        ..shader = const LinearGradient(
          begin: Alignment.topCenter,
          end: Alignment.bottomCenter,
          colors: <Color>[
            Color(0xFF26313D),
            Color(0xFF151B22),
          ],
        ).createShader(Rect.fromLTWH(0, vp.dy, size.width, cabTop - vp.dy)),
    );

    canvas.drawLine(
      Offset(size.width * 0.24, cabTop + 34),
      Offset(size.width * 0.76, cabTop + 34),
      Paint()
        ..color = const Color(0xFF67717D)
        ..strokeWidth = 2,
    );
  }

  void _drawRails(Canvas canvas, Size size, Offset vp, double cabTop) {
    final Paint darkRail = Paint()
      ..color = const Color(0xFF030405)
      ..strokeCap = StrokeCap.round
      ..strokeWidth = 10;
    final Paint lightRail = Paint()
      ..color = const Color(0xFFB2B9C1)
      ..strokeCap = StrokeCap.round
      ..strokeWidth = 3;

    final List<double> bottomXs = <double>[
      size.width * 0.38,
      size.width * 0.62,
    ];

    for (final double bottomX in bottomXs) {
      final Offset bottom = Offset(bottomX, cabTop + 28);
      canvas.drawLine(vp, bottom, darkRail);
      canvas.drawLine(vp, bottom, lightRail);
    }

    final Paint centerShadow = Paint()
      ..color = Colors.black.withOpacity(0.26)
      ..strokeWidth = 1.5;
    canvas.drawLine(vp, Offset(size.width * 0.5, cabTop + 46), centerShadow);
  }

  void _drawSleepers(Canvas canvas, Size size, Offset vp, double cabTop) {
    final Paint sleeperPaint = Paint()
      ..color = const Color(0xFF51453D)
      ..strokeCap = StrokeCap.round;
    final double phaseOffset = (worldOffset * 0.76) % 1.0;

    for (int i = 0; i < 34; i++) {
      final double phase = _fract(i / 34 + phaseOffset);
      final double t = math.pow(phase, 1.85).toDouble();
      final double y = _lerp(vp.dy + 20, cabTop + 38, t);
      final double halfWidth = _lerp(20, size.width * 0.24, t);
      final double thickness = _lerp(1.0, 6.0, t);

      sleeperPaint
        ..strokeWidth = thickness
        ..color = Color.lerp(
          const Color(0xFF8E7A63),
          const Color(0xFF3A3029),
          t,
        )!
            .withOpacity(_lerp(0.25, 0.95, t));

      canvas.drawLine(
        Offset(vp.dx - halfWidth, y),
        Offset(vp.dx + halfWidth, y),
        sleeperPaint,
      );
    }
  }

  void _drawCatenary(Canvas canvas, Size size, Offset vp, double cabTop) {
    final Paint polePaint = Paint()
      ..color = const Color(0xFF8D98A5)
      ..strokeCap = StrokeCap.round;
    final Paint wirePaint = Paint()
      ..color = const Color(0xFFB7C5D6).withOpacity(0.20)
      ..strokeWidth = 0.9;
    final double phaseOffset = (worldOffset * 0.42) % 1.0;

    for (int i = 0; i < 12; i++) {
      final double phase = _fract(i / 12 + phaseOffset);
      final double t = math.pow(phase, 1.58).toDouble();
      final double y = _lerp(vp.dy + 8, cabTop - 8, t);
      final double leftX = _lerp(vp.dx - 18, size.width * 0.16, t);
      final double rightX = _lerp(vp.dx + 18, size.width * 0.84, t);
      final double poleHeight = _lerp(16, size.height * 0.30, t);
      final double stroke = _lerp(0.8, 5.5, t);

      polePaint.strokeWidth = stroke;
      for (final double x in <double>[leftX, rightX]) {
        final Offset bottom = Offset(x, y);
        final Offset top = Offset(x, y - poleHeight);
        canvas.drawLine(bottom, top, polePaint);
        canvas.drawLine(
          top,
          Offset(x + (x < vp.dx ? 34 : -34) * t, top.dy),
          polePaint..strokeWidth = stroke * 0.62,
        );
      }
    }

    final Offset leftWireEnd = Offset(vp.dx - 9, vp.dy - 20);
    final Offset rightWireEnd = Offset(vp.dx + 9, vp.dy - 20);
    canvas.drawLine(
      Offset(size.width * 0.24, size.height * 0.08),
      leftWireEnd,
      wirePaint,
    );
    canvas.drawLine(
      Offset(size.width * 0.76, size.height * 0.08),
      rightWireEnd,
      wirePaint,
    );
  }

  void _drawSoundBarriers(Canvas canvas, Size size, Offset vp, double cabTop) {
    final Paint barrierPaint = Paint()
      ..shader = const LinearGradient(
        begin: Alignment.topCenter,
        end: Alignment.bottomCenter,
        colors: <Color>[
          Color(0xFF334052),
          Color(0xFF1A202A),
        ],
      ).createShader(Rect.fromLTWH(0, vp.dy, size.width, cabTop - vp.dy));

    final Path left = Path()
      ..moveTo(vp.dx - 58, vp.dy + 22)
      ..lineTo(vp.dx - 92, vp.dy + 62)
      ..lineTo(size.width * 0.02, cabTop + 14)
      ..lineTo(size.width * 0.20, cabTop + 28)
      ..close();
    final Path right = Path()
      ..moveTo(vp.dx + 58, vp.dy + 22)
      ..lineTo(vp.dx + 92, vp.dy + 62)
      ..lineTo(size.width * 0.98, cabTop + 14)
      ..lineTo(size.width * 0.80, cabTop + 28)
      ..close();

    canvas.drawPath(left, barrierPaint);
    canvas.drawPath(right, barrierPaint);
  }

  void _drawStationStructure(
    Canvas canvas,
    Size size,
    Offset vp,
    double cabTop,
  ) {
    final Paint roofPaint = Paint()
      ..shader = const LinearGradient(
        begin: Alignment.topCenter,
        end: Alignment.bottomCenter,
        colors: <Color>[
          Color(0xFF2C343E),
          Color(0xFF12161C),
        ],
      ).createShader(Rect.fromLTWH(0, 0, size.width, cabTop));

    final Path roof = Path()
      ..moveTo(size.width * -0.03, size.height * 0.08)
      ..lineTo(size.width * 0.45, vp.dy - 26)
      ..lineTo(size.width * 0.47, vp.dy + 10)
      ..lineTo(size.width * 0.00, cabTop - 116)
      ..close();
    canvas.drawPath(roof, roofPaint);

    final Paint beamPaint = Paint()
      ..color = const Color(0xFF7D8794).withOpacity(0.72)
      ..strokeWidth = 2;
    for (int i = 0; i < 8; i++) {
      final double t = i / 7;
      canvas.drawLine(
        Offset(size.width * 0.02, _lerp(size.height * 0.10, cabTop - 118, t)),
        Offset(
          _lerp(size.width * 0.44, size.width * 0.02, t),
          _lerp(vp.dy - 22, cabTop - 118, t),
        ),
        beamPaint,
      );
    }
  }

  void _drawStationPlatform(
    Canvas canvas,
    Size size,
    Offset vp,
    double cabTop,
  ) {
    final Paint platformPaint = Paint()
      ..shader = const LinearGradient(
        begin: Alignment.topCenter,
        end: Alignment.bottomCenter,
        colors: <Color>[
          Color(0xFF5A5148),
          Color(0xFF24201E),
        ],
      ).createShader(Rect.fromLTWH(0, vp.dy, size.width * 0.46, cabTop));
    final Path platform = Path()
      ..moveTo(vp.dx - 56, vp.dy + 28)
      ..lineTo(vp.dx - 148, vp.dy + 64)
      ..lineTo(size.width * -0.05, cabTop + 24)
      ..lineTo(size.width * 0.34, cabTop + 40)
      ..close();

    canvas.drawPath(platform, platformPaint);

    final Paint edgePaint = Paint()
      ..color = const Color(0xFFFFB82E)
      ..strokeWidth = 4;
    canvas.drawLine(
      Offset(vp.dx - 58, vp.dy + 32),
      Offset(size.width * 0.34, cabTop + 40),
      edgePaint,
    );

    _drawPassengers(canvas, size, cabTop);
  }

  void _drawPassengers(Canvas canvas, Size size, double cabTop) {
    final Paint bodyPaint = Paint()..color = const Color(0xFF06080C);
    final List<Offset> positions = <Offset>[
      Offset(size.width * 0.12, cabTop - 58),
      Offset(size.width * 0.19, cabTop - 48),
      Offset(size.width * 0.26, cabTop - 72),
      Offset(size.width * 0.33, cabTop - 52),
    ];

    for (final Offset pos in positions) {
      canvas.drawCircle(pos.translate(0, -18), 7, bodyPaint);
      canvas.drawRRect(
        RRect.fromRectAndRadius(
          Rect.fromLTWH(pos.dx - 8, pos.dy - 14, 16, 32),
          const Radius.circular(7),
        ),
        bodyPaint,
      );
    }
  }

  void _drawFrontGlassReflection(Canvas canvas, Size size) {
    final Paint reflectionPaint = Paint()
      ..shader = LinearGradient(
        begin: Alignment.topLeft,
        end: Alignment.bottomRight,
        colors: <Color>[
          Colors.white.withOpacity(0.06),
          Colors.transparent,
          Colors.white.withOpacity(0.03),
        ],
        stops: const <double>[0, 0.35, 1],
      ).createShader(Offset.zero & size);

    final Path reflection = Path()
      ..moveTo(size.width * 0.03, 0)
      ..lineTo(size.width * 0.28, 0)
      ..lineTo(size.width * 0.12, size.height * 0.68)
      ..lineTo(size.width * -0.02, size.height * 0.70)
      ..close();
    canvas.drawPath(reflection, reflectionPaint);
  }

  double _fract(double value) => value - value.floorToDouble();

  double _lerp(double a, double b, double t) => a + (b - a) * t;

  @override
  bool shouldRepaint(covariant RailwayBackgroundPainter oldDelegate) {
    return oldDelegate.speedKmh != speedKmh ||
        oldDelegate.worldOffset != worldOffset ||
        oldDelegate.isStationMode != isStationMode;
  }
}

class TrainCabPainter extends CustomPainter {
  const TrainCabPainter({
    required this.speedKmh,
    required this.notchLabel,
    required this.isStationMode,
    required this.compactLayout,
  });

  final double speedKmh;
  final String notchLabel;
  final bool isStationMode;
  final bool compactLayout;

  @override
  void paint(Canvas canvas, Size size) {
    final Rect panelRect = Offset.zero & size;
    canvas.drawRect(
      panelRect,
      Paint()
        ..shader = const LinearGradient(
          begin: Alignment.topCenter,
          end: Alignment.bottomCenter,
          colors: <Color>[
            Color(0xFF20242B),
            Color(0xFF07090D),
          ],
        ).createShader(panelRect),
    );

    canvas.drawLine(
      Offset(0, 0),
      Offset(size.width, 0),
      Paint()
        ..color = const Color(0xFF66717B)
        ..strokeWidth = 2,
    );

    if (!compactLayout) {
      _drawDigitalPanel(canvas, size);
      _drawIndicatorLamps(canvas, size);
      _drawLever(canvas, size);
    } else {
      _drawCompactCabDetails(canvas, size);
    }
  }

  void _drawCompactCabDetails(Canvas canvas, Size size) {
    final List<_LampSpec> lamps = <_LampSpec>[
      _LampSpec('ATS', const Color(0xFF42FF8C), true),
      _LampSpec('EB', const Color(0xFFFF4E4E), false),
      _LampSpec('DOOR', const Color(0xFFFFB52E), isStationMode),
    ];

    for (int i = 0; i < lamps.length; i++) {
      final _LampSpec lamp = lamps[i];
      final Offset center = Offset(
        size.width * 0.66 + i * 44,
        size.height * 0.36,
      );
      final Color color = lamp.active ? lamp.color : const Color(0xFF30353A);
      canvas.drawCircle(center, 13, Paint()..color = color.withOpacity(0.28));
      canvas.drawCircle(center, 8, Paint()..color = color);
      _drawPanelText(
        canvas,
        lamp.label,
        Offset(center.dx - 16, center.dy + 15),
        const Color(0xFFB9C5D1),
        8,
      );
    }
  }

  void _drawDigitalPanel(Canvas canvas, Size size) {
    final Rect outer = Rect.fromLTWH(size.width * 0.30, 28, 220, 92);
    canvas.drawRRect(
      RRect.fromRectAndRadius(outer, const Radius.circular(10)),
      Paint()..color = const Color(0xFF111821),
    );
    canvas.drawRRect(
      RRect.fromRectAndRadius(outer.deflate(5), const Radius.circular(7)),
      Paint()..color = const Color(0xFF07120E),
    );

    _drawPanelText(
      canvas,
      '速度 ${speedKmh.round().toString().padLeft(3, '0')} km/h',
      Offset(outer.left + 18, outer.top + 16),
      const Color(0xFF47FF9C),
      20,
    );
    _drawPanelText(
      canvas,
      'ノッチ $notchLabel',
      Offset(outer.left + 18, outer.top + 48),
      const Color(0xFFFFB02E),
      18,
    );
    _drawPanelText(
      canvas,
      isStationMode ? '駅構内 低速注意' : '高架区間 進行',
      Offset(outer.left + 18, outer.top + 70),
      const Color(0xFF9ACBFF),
      13,
    );
  }

  void _drawIndicatorLamps(Canvas canvas, Size size) {
    final List<_LampSpec> lamps = <_LampSpec>[
      _LampSpec('ATS', const Color(0xFF42FF8C), true),
      _LampSpec('EB', const Color(0xFFFF4E4E), false),
      _LampSpec('DOOR', const Color(0xFFFFB52E), isStationMode),
      _LampSpec('PWR', const Color(0xFF4BC3FF), speedKmh > 1),
    ];

    for (int i = 0; i < lamps.length; i++) {
      final _LampSpec lamp = lamps[i];
      final double x = size.width * 0.57 + i * 64;
      final Offset center = Offset(x, 58);
      final Color color = lamp.active ? lamp.color : const Color(0xFF30353A);
      canvas.drawCircle(
        center,
        14,
        Paint()..color = color.withOpacity(lamp.active ? 0.35 : 0.18),
      );
      canvas.drawCircle(center, 8, Paint()..color = color);
      _drawPanelText(
        canvas,
        lamp.label,
        Offset(center.dx - 17, center.dy + 18),
        const Color(0xFFB9C5D1),
        10,
      );
    }
  }

  void _drawLever(Canvas canvas, Size size) {
    final Offset base = Offset(size.width * 0.76, 128);
    canvas.drawOval(
      Rect.fromCenter(center: base, width: 112, height: 34),
      Paint()..color = const Color(0xFF14171B),
    );
    canvas.drawOval(
      Rect.fromCenter(center: base, width: 86, height: 21),
      Paint()..color = const Color(0xFF313944),
    );

    final double angle = switch (notchLabel[0]) {
      'P' => -0.72,
      'B' => 0.82,
      _ => 0.0,
    };
    final double length = 66;
    final Offset grip =
        base.translate(math.sin(angle) * length, -math.cos(angle) * length);

    canvas.drawLine(
      base,
      grip,
      Paint()
        ..color = const Color(0xFF999FA7)
        ..strokeWidth = 10
        ..strokeCap = StrokeCap.round,
    );
    canvas.drawCircle(
      grip,
      18,
      Paint()
        ..shader = const RadialGradient(
          colors: <Color>[
            Color(0xFF2F3743),
            Color(0xFF080A0F),
          ],
        ).createShader(Rect.fromCircle(center: grip, radius: 22)),
    );
  }

  void _drawPanelText(
    Canvas canvas,
    String text,
    Offset offset,
    Color color,
    double fontSize,
  ) {
    final TextPainter painter = TextPainter(
      text: TextSpan(
        text: text,
        style: TextStyle(
          color: color,
          fontSize: fontSize,
          fontWeight: FontWeight.w700,
          letterSpacing: 0,
        ),
      ),
      textDirection: TextDirection.ltr,
    )..layout();
    painter.paint(canvas, offset);
  }

  @override
  bool shouldRepaint(covariant TrainCabPainter oldDelegate) {
    return oldDelegate.speedKmh != speedKmh ||
        oldDelegate.notchLabel != notchLabel ||
        oldDelegate.isStationMode != isStationMode ||
        oldDelegate.compactLayout != compactLayout;
  }
}

class SpeedGaugePainter extends CustomPainter {
  const SpeedGaugePainter({
    required this.speedKmh,
    required this.speedLimit,
  });

  final double speedKmh;
  final double speedLimit;

  @override
  void paint(Canvas canvas, Size size) {
    final Offset center = Offset(size.width / 2, size.height / 2);
    final double radius = math.min(size.width, size.height) / 2 - 8;
    final Rect arcRect = Rect.fromCircle(center: center, radius: radius);
    const double startAngle = math.pi * 0.78;
    const double sweepAngle = math.pi * 1.44;

    canvas.drawCircle(
        center, radius + 7, Paint()..color = const Color(0xFF05070A));
    canvas.drawCircle(center, radius, Paint()..color = const Color(0xFF111821));

    canvas.drawArc(
      arcRect,
      startAngle,
      sweepAngle,
      false,
      Paint()
        ..color = const Color(0xFF3A4450)
        ..strokeWidth = 9
        ..style = PaintingStyle.stroke,
    );

    final double limitT = (speedLimit / 120).clamp(0.0, 1.0);
    canvas.drawArc(
      arcRect,
      startAngle,
      sweepAngle * limitT,
      false,
      Paint()
        ..color = const Color(0xFF35DB7A)
        ..strokeWidth = 7
        ..style = PaintingStyle.stroke,
    );

    for (int value = 0; value <= 120; value += 10) {
      final double t = value / 120;
      final double angle = startAngle + sweepAngle * t;
      final Offset outer = center.translate(
        math.cos(angle) * radius,
        math.sin(angle) * radius,
      );
      final Offset inner = center.translate(
        math.cos(angle) * (radius - (value % 20 == 0 ? 14 : 8)),
        math.sin(angle) * (radius - (value % 20 == 0 ? 14 : 8)),
      );
      canvas.drawLine(
        outer,
        inner,
        Paint()
          ..color = const Color(0xFFDCE6F1)
          ..strokeWidth = value % 20 == 0 ? 2 : 1,
      );

      if (value % 20 == 0) {
        _drawGaugeText(
          canvas,
          '$value',
          center.translate(
            math.cos(angle) * (radius - 28),
            math.sin(angle) * (radius - 28),
          ),
          value == 0 ? 10 : 9,
        );
      }
    }

    final double needleT = (speedKmh / 120).clamp(0.0, 1.0);
    final double needleAngle = startAngle + sweepAngle * needleT;
    final Offset needleEnd = center.translate(
      math.cos(needleAngle) * (radius - 22),
      math.sin(needleAngle) * (radius - 22),
    );

    canvas.drawLine(
      center,
      needleEnd,
      Paint()
        ..color = const Color(0xFFFF9F2E)
        ..strokeWidth = 4
        ..strokeCap = StrokeCap.round,
    );
    canvas.drawCircle(center, 8, Paint()..color = const Color(0xFFFF9F2E));
    _drawGaugeText(canvas, '${speedKmh.round()}', center.translate(0, 24), 20);
  }

  void _drawGaugeText(Canvas canvas, String text, Offset center, double size) {
    final TextPainter painter = TextPainter(
      text: TextSpan(
        text: text,
        style: TextStyle(
          color: const Color(0xFFEAF2FF),
          fontSize: size,
          fontWeight: FontWeight.w800,
          letterSpacing: 0,
        ),
      ),
      textAlign: TextAlign.center,
      textDirection: TextDirection.ltr,
    )..layout();
    painter.paint(
      canvas,
      center - Offset(painter.width / 2, painter.height / 2),
    );
  }

  @override
  bool shouldRepaint(covariant SpeedGaugePainter oldDelegate) {
    return oldDelegate.speedKmh != speedKmh ||
        oldDelegate.speedLimit != speedLimit;
  }
}

class SimulatorHud extends StatelessWidget {
  const SimulatorHud({
    super.key,
    required this.speedKmh,
    required this.speedLimit,
    required this.currentNotch,
    required this.progress,
    this.nextStationName,
    this.nextStationDistanceMeters,
    required this.isStationMode,
    required this.onStationModeChanged,
    required this.cabHeight,
    required this.portraitLayout,
  });

  final double speedKmh;
  final int speedLimit;
  final String currentNotch;
  final double progress;
  final String? nextStationName;
  final int? nextStationDistanceMeters;
  final bool isStationMode;
  final ValueChanged<bool> onStationModeChanged;
  final double cabHeight;
  final bool portraitLayout;

  static const List<String> _notches = <String>[
    'B7',
    'B6',
    'B5',
    'B4',
    'B3',
    'B2',
    'B1',
    'N',
    'P1',
    'P2',
    'P3',
    'P4',
    'P5',
  ];

  @override
  Widget build(BuildContext context) {
    return LayoutBuilder(
      builder: (BuildContext context, BoxConstraints constraints) {
        final bool shortLandscape =
            !portraitLayout && constraints.maxHeight < 560;
        final double topPad = shortLandscape ? 10 : 22;
        final double missionWidth = shortLandscape ? 232 : 260;
        final double modeTop = shortLandscape ? 8 : 22;
        final double speedTop = shortLandscape ? 64 : 20;
        final double speedFontSize = shortLandscape ? 22 : 26;
        final double limitFontSize = shortLandscape ? 13 : 15;
        final double notchTop = shortLandscape ? 136 : 112;
        final double notchHeight = shortLandscape ? 14 : 20;
        final double notchFontSize = shortLandscape ? 9 : 11;
        final double progressWidth = shortLandscape ? 300 : 310;

        if (portraitLayout) {
          return Stack(
            children: <Widget>[
              if (nextStationName != null)
                Positioned(
                  top: 12,
                  left: 72,
                  right: 72,
                  child: _StationBoard(
                    stationName: nextStationName!,
                    distanceMeters: nextStationDistanceMeters,
                  ),
                ),
              Positioned(
                left: 14,
                top: nextStationName == null ? 70 : 104,
                right: 178,
                child: _HudPanel(
                  padding: const EdgeInsets.fromLTRB(12, 11, 12, 12),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    mainAxisSize: MainAxisSize.min,
                    children: const <Widget>[
                      Text(
                        'MISSION',
                        style: TextStyle(
                          color: Color(0xFF49E889),
                          fontSize: 12,
                          fontWeight: FontWeight.w900,
                          letterSpacing: 1.2,
                        ),
                      ),
                      SizedBox(height: 7),
                      Text(
                        '定刻到着',
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: TextStyle(
                          color: Colors.white,
                          fontSize: 17,
                          fontWeight: FontWeight.w900,
                        ),
                      ),
                      SizedBox(height: 4),
                      Text(
                        '速度を守って運転',
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: TextStyle(
                          color: Color(0xFFB8C5D1),
                          fontSize: 13,
                          fontWeight: FontWeight.w700,
                        ),
                      ),
                    ],
                  ),
                ),
              ),
              Positioned(
                right: 14,
                top: nextStationName == null ? 70 : 104,
                width: 150,
                child: _HudPanel(
                  padding: const EdgeInsets.fromLTRB(12, 10, 12, 10),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.end,
                    mainAxisSize: MainAxisSize.min,
                    children: <Widget>[
                      FittedBox(
                        fit: BoxFit.scaleDown,
                        alignment: Alignment.centerRight,
                        child: Text(
                          '速度 ${speedKmh.round()} km/h',
                          style: const TextStyle(
                            color: Color(0xFFFFB02E),
                            fontSize: 24,
                            fontWeight: FontWeight.w900,
                          ),
                        ),
                      ),
                      const SizedBox(height: 2),
                      Text(
                        '制限 $speedLimit km/h',
                        style: const TextStyle(
                          color: Color(0xFF45E58B),
                          fontSize: 14,
                          fontWeight: FontWeight.w900,
                        ),
                      ),
                    ],
                  ),
                ),
              ),
              Positioned(
                right: 14,
                top: nextStationName == null ? 160 : 194,
                width: 58,
                child: _HudPanel(
                  padding:
                      const EdgeInsets.symmetric(horizontal: 6, vertical: 7),
                  child: Column(
                    mainAxisSize: MainAxisSize.min,
                    children: _notches.map((String notch) {
                      final bool active = notch == currentNotch;
                      return AnimatedContainer(
                        duration: const Duration(milliseconds: 120),
                        height: 17,
                        margin: const EdgeInsets.symmetric(vertical: 1),
                        alignment: Alignment.center,
                        decoration: BoxDecoration(
                          color: active
                              ? const Color(0xFFFF9F2E)
                              : const Color(0xFF121820),
                          borderRadius: BorderRadius.circular(4),
                          border: Border.all(
                            color: active
                                ? const Color(0xFFFFD08A)
                                : const Color(0xFF334151),
                          ),
                        ),
                        child: Text(
                          notch,
                          style: TextStyle(
                            color:
                                active ? Colors.black : const Color(0xFFC5D1DE),
                            fontSize: 10,
                            fontWeight: FontWeight.w900,
                          ),
                        ),
                      );
                    }).toList(),
                  ),
                ),
              ),
              Positioned(
                left: 14,
                right: 14,
                bottom: cabHeight + 14,
                child: _HudPanel(
                  padding: const EdgeInsets.fromLTRB(12, 10, 12, 12),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    mainAxisSize: MainAxisSize.min,
                    children: <Widget>[
                      Row(
                        mainAxisAlignment: MainAxisAlignment.spaceBetween,
                        children: <Widget>[
                          const Text(
                            '進行率',
                            style: TextStyle(
                              color: Color(0xFFDDE9F3),
                              fontSize: 13,
                              fontWeight: FontWeight.w900,
                            ),
                          ),
                          Text(
                            '${(progress * 100).round()}%',
                            style: const TextStyle(
                              color: Color(0xFF49E889),
                              fontSize: 13,
                              fontWeight: FontWeight.w900,
                            ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 8),
                      ClipRRect(
                        borderRadius: BorderRadius.circular(8),
                        child: LinearProgressIndicator(
                          minHeight: 10,
                          value: progress,
                          backgroundColor: const Color(0xFF202A36),
                          valueColor: const AlwaysStoppedAnimation<Color>(
                            Color(0xFF49E889),
                          ),
                        ),
                      ),
                    ],
                  ),
                ),
              ),
            ],
          );
        }

        return Stack(
          children: <Widget>[
            if (nextStationName != null)
              Positioned(
                top: shortLandscape ? 8 : 18,
                left: 0,
                right: 0,
                child: Center(
                  child: _StationBoard(
                    stationName: nextStationName!,
                    distanceMeters: nextStationDistanceMeters,
                  ),
                ),
              ),
            Positioned(
              left: topPad,
              top: topPad,
              width: missionWidth,
              child: _HudPanel(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  mainAxisSize: MainAxisSize.min,
                  children: const <Widget>[
                    Text(
                      'MISSION',
                      style: TextStyle(
                        color: Color(0xFF49E889),
                        fontSize: 13,
                        fontWeight: FontWeight.w900,
                        letterSpacing: 1.2,
                      ),
                    ),
                    SizedBox(height: 8),
                    Text(
                      '定刻通りに目的地へ到着しよう',
                      style: TextStyle(
                        color: Colors.white,
                        fontSize: 16,
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                    SizedBox(height: 5),
                    Text(
                      '速度を守って運転',
                      style: TextStyle(
                        color: Color(0xFFB8C5D1),
                        fontSize: 14,
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                  ],
                ),
              ),
            ),
            Positioned(
              top: nextStationName == null ? modeTop : modeTop + 44,
              left: 0,
              right: 0,
              child: Center(
                child: _ModeSwitch(
                  isStationMode: isStationMode,
                  onChanged: onStationModeChanged,
                ),
              ),
            ),
            Positioned(
              right: 22,
              top: speedTop,
              child: _HudPanel(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.end,
                  mainAxisSize: MainAxisSize.min,
                  children: <Widget>[
                    Text(
                      '速度 ${speedKmh.round()} km/h',
                      style: TextStyle(
                        color: const Color(0xFFFFB02E),
                        fontSize: speedFontSize,
                        fontWeight: FontWeight.w900,
                      ),
                    ),
                    const SizedBox(height: 3),
                    Text(
                      '制限 $speedLimit km/h',
                      style: TextStyle(
                        color: const Color(0xFF45E58B),
                        fontSize: limitFontSize,
                        fontWeight: FontWeight.w800,
                      ),
                    ),
                  ],
                ),
              ),
            ),
            Positioned(
              right: 24,
              top: notchTop,
              width: 74,
              child: _HudPanel(
                padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 9),
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: _notches.map((String notch) {
                    final bool active = notch == currentNotch;
                    return AnimatedContainer(
                      duration: const Duration(milliseconds: 120),
                      height: notchHeight,
                      margin: const EdgeInsets.symmetric(vertical: 1),
                      alignment: Alignment.center,
                      decoration: BoxDecoration(
                        color: active
                            ? const Color(0xFFFF9F2E)
                            : const Color(0xFF121820),
                        borderRadius: BorderRadius.circular(4),
                        border: Border.all(
                          color: active
                              ? const Color(0xFFFFD08A)
                              : const Color(0xFF334151),
                        ),
                      ),
                      child: Text(
                        notch,
                        style: TextStyle(
                          color:
                              active ? Colors.black : const Color(0xFFC5D1DE),
                          fontSize: notchFontSize,
                          fontWeight: FontWeight.w900,
                        ),
                      ),
                    );
                  }).toList(),
                ),
              ),
            ),
            Positioned(
              left: 24,
              bottom: cabHeight + 18,
              width: progressWidth,
              child: _HudPanel(
                padding: const EdgeInsets.fromLTRB(12, 10, 12, 12),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  mainAxisSize: MainAxisSize.min,
                  children: <Widget>[
                    Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: <Widget>[
                        const Text(
                          '進行率',
                          style: TextStyle(
                            color: Color(0xFFDDE9F3),
                            fontSize: 13,
                            fontWeight: FontWeight.w800,
                          ),
                        ),
                        Text(
                          '${(progress * 100).round()}%',
                          style: const TextStyle(
                            color: Color(0xFF49E889),
                            fontSize: 13,
                            fontWeight: FontWeight.w800,
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 8),
                    ClipRRect(
                      borderRadius: BorderRadius.circular(8),
                      child: LinearProgressIndicator(
                        minHeight: 10,
                        value: progress,
                        backgroundColor: const Color(0xFF202A36),
                        valueColor: const AlwaysStoppedAnimation<Color>(
                          Color(0xFF49E889),
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ],
        );
      },
    );
  }
}

class ControlButtons extends StatelessWidget {
  const ControlButtons({
    super.key,
    required this.onPower,
    required this.onBrake,
    required this.onRelease,
  });

  final VoidCallback onPower;
  final VoidCallback onBrake;
  final VoidCallback onRelease;

  @override
  Widget build(BuildContext context) {
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: <Widget>[
        _ControlButton(
          label: '加速',
          color: const Color(0xFF21B86B),
          icon: Icons.keyboard_arrow_up_rounded,
          onPressed: onPower,
        ),
        const SizedBox(width: 10),
        _ControlButton(
          label: '解除',
          color: const Color(0xFF44515F),
          icon: Icons.radio_button_unchecked_rounded,
          onPressed: onRelease,
        ),
        const SizedBox(width: 10),
        _ControlButton(
          label: 'ブレーキ',
          color: const Color(0xFFFF9F2E),
          icon: Icons.keyboard_arrow_down_rounded,
          onPressed: onBrake,
        ),
      ],
    );
  }
}

class _ControlButton extends StatelessWidget {
  const _ControlButton({
    required this.label,
    required this.color,
    required this.icon,
    required this.onPressed,
  });

  final String label;
  final Color color;
  final IconData icon;
  final VoidCallback onPressed;

  @override
  Widget build(BuildContext context) {
    return SizedBox(
      width: 104,
      height: 58,
      child: ElevatedButton.icon(
        onPressed: onPressed,
        icon: Icon(icon, size: 24),
        label: FittedBox(
          fit: BoxFit.scaleDown,
          child: Text(label, maxLines: 1),
        ),
        style: ElevatedButton.styleFrom(
          backgroundColor: color,
          foregroundColor: Colors.white,
          elevation: 8,
          shadowColor: color.withOpacity(0.35),
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(10),
          ),
          textStyle: const TextStyle(
            fontSize: 15,
            fontWeight: FontWeight.w900,
          ),
        ),
      ),
    );
  }
}

class _StationBoard extends StatelessWidget {
  const _StationBoard({
    required this.stationName,
    this.distanceMeters,
  });

  final String stationName;
  final int? distanceMeters;

  @override
  Widget build(BuildContext context) {
    final String distanceText =
        distanceMeters == null ? '' : 'あと ${distanceMeters}m';

    return Container(
      constraints: const BoxConstraints(
        minWidth: 210,
        maxWidth: 280,
      ),
      padding: const EdgeInsets.fromLTRB(14, 8, 14, 9),
      decoration: BoxDecoration(
        color: const Color(0xFF050A08).withOpacity(0.84),
        borderRadius: BorderRadius.circular(8),
        border: Border.all(color: const Color(0xFF2C5E45), width: 1.5),
        boxShadow: <BoxShadow>[
          BoxShadow(
            color: const Color(0xFF44FF99).withOpacity(0.12),
            blurRadius: 18,
          ),
        ],
      ),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: <Widget>[
          const Text(
            'つぎは',
            style: TextStyle(
              color: Color(0xFF6DFFAE),
              fontSize: 12,
              fontWeight: FontWeight.w800,
              letterSpacing: 0,
            ),
          ),
          const SizedBox(height: 2),
          FittedBox(
            fit: BoxFit.scaleDown,
            child: Text(
              stationName,
              maxLines: 1,
              style: const TextStyle(
                color: Color(0xFFFFB02E),
                fontSize: 22,
                fontWeight: FontWeight.w900,
                letterSpacing: 0,
              ),
            ),
          ),
          if (distanceText.isNotEmpty) ...<Widget>[
            const SizedBox(height: 1),
            Text(
              distanceText,
              style: const TextStyle(
                color: Color(0xFF9EEEC3),
                fontSize: 12,
                fontWeight: FontWeight.w800,
                letterSpacing: 0,
              ),
            ),
          ],
        ],
      ),
    );
  }
}

class _ModeSwitch extends StatelessWidget {
  const _ModeSwitch({
    required this.isStationMode,
    required this.onChanged,
  });

  final bool isStationMode;
  final ValueChanged<bool> onChanged;

  @override
  Widget build(BuildContext context) {
    return DecoratedBox(
      decoration: BoxDecoration(
        color: Colors.black.withOpacity(0.54),
        borderRadius: BorderRadius.circular(8),
        border: Border.all(color: const Color(0xFF536477)),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: <Widget>[
          _ModeSegment(
            label: '駅構内',
            active: isStationMode,
            onTap: () => onChanged(true),
          ),
          _ModeSegment(
            label: '走行中',
            active: !isStationMode,
            onTap: () => onChanged(false),
          ),
        ],
      ),
    );
  }
}

class _ModeSegment extends StatelessWidget {
  const _ModeSegment({
    required this.label,
    required this.active,
    required this.onTap,
  });

  final String label;
  final bool active;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    return InkWell(
      onTap: onTap,
      child: AnimatedContainer(
        duration: const Duration(milliseconds: 140),
        padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 9),
        decoration: BoxDecoration(
          color: active ? const Color(0xFFFF9F2E) : Colors.transparent,
          borderRadius: BorderRadius.circular(7),
        ),
        child: Text(
          label,
          style: TextStyle(
            color: active ? Colors.black : const Color(0xFFE5EDF5),
            fontSize: 13,
            fontWeight: FontWeight.w900,
          ),
        ),
      ),
    );
  }
}

class _HudPanel extends StatelessWidget {
  const _HudPanel({
    required this.child,
    this.padding = const EdgeInsets.all(14),
  });

  final Widget child;
  final EdgeInsets padding;

  @override
  Widget build(BuildContext context) {
    return DecoratedBox(
      decoration: BoxDecoration(
        color: Colors.black.withOpacity(0.58),
        borderRadius: BorderRadius.circular(10),
        border: Border.all(color: const Color(0xFF38485A)),
        boxShadow: <BoxShadow>[
          BoxShadow(
            color: Colors.black.withOpacity(0.24),
            blurRadius: 16,
            offset: const Offset(0, 8),
          ),
        ],
      ),
      child: Padding(
        padding: padding,
        child: child,
      ),
    );
  }
}

class _LampSpec {
  const _LampSpec(this.label, this.color, this.active);

  final String label;
  final Color color;
  final bool active;
}
