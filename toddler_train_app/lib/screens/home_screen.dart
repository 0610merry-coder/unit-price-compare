import 'package:flutter/material.dart';

import '../models/train_type.dart';
import '../widgets/app_design.dart';
import '../widgets/train_artwork.dart';
import 'train_select_screen.dart';

class HomeScreen extends StatelessWidget {
  const HomeScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Container(
        decoration: const BoxDecoration(
          gradient: LinearGradient(
            begin: Alignment.topCenter,
            end: Alignment.bottomCenter,
            colors: <Color>[
              TrainAppPalette.sky,
              TrainAppPalette.peach,
              TrainAppPalette.softCream,
            ],
          ),
        ),
        child: SafeArea(
          child: LayoutBuilder(
            builder: (BuildContext context, BoxConstraints constraints) {
              final double groundHeight =
                  (constraints.maxHeight * 0.34).clamp(240.0, 300.0);

              return Stack(
                children: <Widget>[
                  Positioned(
                    top: 24,
                    right: -28,
                    child: Container(
                      width: 170,
                      height: 170,
                      decoration: BoxDecoration(
                        color: const Color(0xFFFFD25A),
                        shape: BoxShape.circle,
                        boxShadow: <BoxShadow>[
                          BoxShadow(
                            color: const Color(0xFFFFC850).withOpacity(0.55),
                            blurRadius: 70,
                          ),
                        ],
                      ),
                    ),
                  ),
                  const Positioned(
                    top: 118,
                    left: 34,
                    child: _Cloud(width: 84, height: 30),
                  ),
                  const Positioned(
                    top: 184,
                    right: 44,
                    child: _Cloud(width: 66, height: 24),
                  ),
                  Positioned(
                    left: 0,
                    right: 0,
                    bottom: 0,
                    height: groundHeight,
                    child: const _HomeGround(),
                  ),
                  Positioned(
                    left: 0,
                    right: 0,
                    bottom: groundHeight - 130,
                    child: const Center(
                      child: TrainArtwork(
                        trainType: TrainType.doctorYellow,
                        width: 280,
                      ),
                    ),
                  ),
                  Padding(
                    padding: const EdgeInsets.fromLTRB(20, 12, 20, 24),
                    child: Column(
                      children: <Widget>[
                        Row(
                          children: <Widget>[
                            const Spacer(),
                            RoundedPanel(
                              color: Colors.white.withOpacity(0.86),
                              radius: 18,
                              padding: const EdgeInsets.symmetric(
                                horizontal: 14,
                                vertical: 7,
                              ),
                              child: const Text(
                                '\u3072\u308b',
                                style: TextStyle(
                                  color: TrainAppPalette.navySoft,
                                  fontSize: 13,
                                  fontWeight: FontWeight.w800,
                                ),
                              ),
                            ),
                          ],
                        ),
                        const SizedBox(height: 40),
                        const Text(
                          '\u3067\u3093\u3057\u3083\u3067\n\u3042\u305d\u307c\u3046',
                          textAlign: TextAlign.center,
                          style: TextStyle(
                            fontSize: 46,
                            height: 1.05,
                            fontWeight: FontWeight.w900,
                            color: TrainAppPalette.navy,
                          ),
                        ),
                        const SizedBox(height: 12),
                        const Text(
                          '\u3059\u304d\u306a \u3067\u3093\u3057\u3083\u3092 \u3048\u3089\u3093\u3067\n'
                          '\u3057\u3085\u3063\u3071\u3064 \u3057\u3088\u3046\uff01',
                          textAlign: TextAlign.center,
                          style: TextStyle(
                            fontSize: 22,
                            height: 1.35,
                            fontWeight: FontWeight.w800,
                            color: TrainAppPalette.navySoft,
                          ),
                        ),
                        const Spacer(),
                        Container(
                          decoration: BoxDecoration(
                            borderRadius: BorderRadius.circular(48),
                            boxShadow: raisedShadow(
                              TrainAppPalette.redShadow,
                              offsetY: 8,
                              blur: 18,
                              opacity: 0.30,
                            ),
                          ),
                          child: LargeKidButton(
                            label: '\u306f\u3058\u3081\u308b',
                            icon: Icons.play_arrow_rounded,
                            color: TrainAppPalette.red,
                            shadowColor: TrainAppPalette.redShadow,
                            onPressed: () {
                              Navigator.of(context).push(
                                MaterialPageRoute<void>(
                                  builder: (_) => const TrainSelectScreen(),
                                ),
                              );
                            },
                            height: 96,
                            fontSize: 34,
                            width: double.infinity,
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
              );
            },
          ),
        ),
      ),
    );
  }
}

class _HomeGround extends StatelessWidget {
  const _HomeGround();

  @override
  Widget build(BuildContext context) {
    return Stack(
      children: <Widget>[
        Positioned.fill(
          child: Container(
            decoration: const BoxDecoration(
              gradient: LinearGradient(
                begin: Alignment.topCenter,
                end: Alignment.bottomCenter,
                colors: <Color>[
                  TrainAppPalette.grass,
                  TrainAppPalette.darkGrass,
                ],
              ),
              borderRadius: BorderRadius.vertical(
                top: Radius.elliptical(240, 42),
              ),
            ),
          ),
        ),
        Positioned(
          top: 12,
          left: -40,
          right: -40,
          child: Container(
            height: 56,
            decoration: BoxDecoration(
              color: Colors.white.withOpacity(0.18),
              borderRadius: BorderRadius.circular(999),
            ),
          ),
        ),
        Positioned(
          bottom: 138,
          left: 0,
          right: 0,
          child: Container(
            height: 22,
            color: const Color(0xFF6B4A2B),
          ),
        ),
        for (int i = 0; i < 8; i++)
          Positioned(
            bottom: 124,
            left: i * 55,
            child: Container(
              width: 36,
              height: 8,
              decoration: BoxDecoration(
                color: const Color(0xFF8C6A45),
                borderRadius: BorderRadius.circular(2),
              ),
            ),
          ),
      ],
    );
  }
}

class _Cloud extends StatelessWidget {
  const _Cloud({
    required this.width,
    required this.height,
  });

  final double width;
  final double height;

  @override
  Widget build(BuildContext context) {
    return SizedBox(
      width: width,
      height: height,
      child: Stack(
        children: <Widget>[
          Positioned(
            left: 0,
            bottom: 0,
            child: _bubble(width * 0.34, height * 0.62),
          ),
          Positioned(
            left: width * 0.24,
            top: 0,
            child: _bubble(width * 0.42, height * 0.70),
          ),
          Positioned(
            right: 0,
            bottom: height * 0.06,
            child: _bubble(width * 0.32, height * 0.56),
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
        color: Colors.white.withOpacity(0.95),
        borderRadius: BorderRadius.circular(h),
      ),
    );
  }
}
