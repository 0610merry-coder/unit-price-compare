import 'package:flutter/material.dart';

import '../models/train_type.dart';
import '../widgets/app_design.dart';
import '../widgets/train_artwork.dart';
import 'drive_screen.dart';
import 'real_drive_screen.dart';

class TrainSelectScreen extends StatefulWidget {
  const TrainSelectScreen({super.key});

  @override
  State<TrainSelectScreen> createState() => _TrainSelectScreenState();
}

class _TrainSelectScreenState extends State<TrainSelectScreen> {
  TrainType _selectedTrain = TrainType.hayabusa;

  @override
  Widget build(BuildContext context) {
    final List<TrainType> trains = TrainType.values;

    return Scaffold(
      backgroundColor: TrainAppPalette.cream,
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.fromLTRB(14, 10, 14, 20),
          child: Column(
            children: <Widget>[
              Container(
                padding: const EdgeInsets.fromLTRB(10, 8, 10, 10),
                decoration: BoxDecoration(
                  color: TrainAppPalette.warmBorder,
                  borderRadius: BorderRadius.circular(24),
                ),
                child: Row(
                  children: <Widget>[
                    CircleIconChip(
                      icon: Icons.arrow_back_rounded,
                      size: 40,
                      foregroundColor: TrainAppPalette.navySoft,
                      onTap: () => Navigator.of(context).pop(),
                    ),
                    const Expanded(
                      child: Text(
                        '\u3067\u3093\u3057\u3083\u3092 \u3048\u3089\u307c\u3046',
                        textAlign: TextAlign.center,
                        style: TextStyle(
                          color: TrainAppPalette.navySoft,
                          fontSize: 20,
                          fontWeight: FontWeight.w900,
                        ),
                      ),
                    ),
                    const SizedBox(width: 40),
                  ],
                ),
              ),
              const SizedBox(height: 14),
              const Align(
                alignment: Alignment.centerLeft,
                child: Padding(
                  padding: EdgeInsets.symmetric(horizontal: 6),
                  child: Text(
                    '\u3059\u304d\u306a \u3067\u3093\u3057\u3083\u3092\n\u3048\u3089\u3093\u3067\u306d',
                    style: TextStyle(
                      color: TrainAppPalette.navy,
                      fontSize: 28,
                      height: 1.15,
                      fontWeight: FontWeight.w900,
                    ),
                  ),
                ),
              ),
              const SizedBox(height: 12),
              Expanded(
                child: GridView.builder(
                  itemCount: trains.length,
                  gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
                    crossAxisCount: 2,
                    crossAxisSpacing: 12,
                    mainAxisSpacing: 12,
                    childAspectRatio: 0.80,
                  ),
                  itemBuilder: (BuildContext context, int index) {
                    final TrainType train = trains[index];
                    return _TrainChoiceCard(
                      trainType: train,
                      selected: train == _selectedTrain,
                      onTap: () {
                        setState(() {
                          _selectedTrain = train;
                        });
                      },
                    );
                  },
                ),
              ),
              const SizedBox(height: 12),
              Row(
                children: <Widget>[
                  Expanded(
                    child: ModePillButton(
                      label: '\u304b\u3093\u305f\u3093\u30e2\u30fc\u30c9',
                      icon: Icons.play_circle_fill_rounded,
                      color: TrainAppPalette.amber,
                      shadowColor: TrainAppPalette.amberShadow,
                      enabled: true,
                      onPressed: () {
                        Navigator.of(context).push(
                          MaterialPageRoute<void>(
                            builder: (_) => DriveScreen(
                              trainType: _selectedTrain,
                            ),
                          ),
                        );
                      },
                    ),
                  ),
                  const SizedBox(width: 10),
                  Expanded(
                    child: ModePillButton(
                      label: '\u30ea\u30a2\u30eb\u30e2\u30fc\u30c9',
                      icon: Icons.speed_rounded,
                      color: TrainAppPalette.blue,
                      shadowColor: TrainAppPalette.blueShadow,
                      enabled: true,
                      onPressed: () {
                        Navigator.of(context).push(
                          MaterialPageRoute<void>(
                            builder: (_) => RealDriveScreen(
                              trainType: _selectedTrain,
                            ),
                          ),
                        );
                      },
                    ),
                  ),
                ],
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _TrainChoiceCard extends StatelessWidget {
  const _TrainChoiceCard({
    required this.trainType,
    required this.selected,
    required this.onTap,
  });

  final TrainType trainType;
  final bool selected;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final Color accent = trainType.bodyColor;

    return Material(
      color: Colors.transparent,
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(22),
        child: AnimatedContainer(
          duration: const Duration(milliseconds: 180),
          padding: const EdgeInsets.all(8),
          decoration: BoxDecoration(
            color: Colors.white,
            borderRadius: BorderRadius.circular(22),
            boxShadow: <BoxShadow>[
              BoxShadow(
                color: Colors.black.withOpacity(0.08),
                blurRadius: 12,
                offset: const Offset(0, 4),
              ),
            ],
            border: Border.all(
              color: selected ? accent : TrainAppPalette.border,
              width: selected ? 3 : 1.5,
            ),
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: <Widget>[
              Expanded(
                child: Stack(
                  children: <Widget>[
                    const Positioned.fill(
                      child: _TrainSceneBackdrop(),
                    ),
                    Positioned(
                      top: 8,
                      right: 8,
                      child: Container(
                        width: 22,
                        height: 22,
                        decoration: BoxDecoration(
                          color:
                              selected ? accent : Colors.white.withOpacity(0.75),
                          shape: BoxShape.circle,
                          border: Border.all(
                            color: selected ? accent : Colors.white,
                            width: 2,
                          ),
                        ),
                        child: Icon(
                          Icons.check_rounded,
                          size: 14,
                          color: selected ? Colors.white : Colors.transparent,
                        ),
                      ),
                    ),
                    Align(
                      alignment: Alignment.bottomCenter,
                      child: Padding(
                        padding: const EdgeInsets.only(bottom: 20),
                        child: TrainArtwork(
                          trainType: trainType,
                          width: trainType == TrainType.tobu ? 138 : 148,
                        ),
                      ),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 8),
              SizedBox(
                height: 42,
                child: Center(
                  child: Text(
                    trainType.label,
                    textAlign: TextAlign.center,
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                    style: const TextStyle(
                      color: TrainAppPalette.navy,
                      fontSize: 17,
                      height: 1.12,
                      fontWeight: FontWeight.w900,
                    ),
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _TrainSceneBackdrop extends StatelessWidget {
  const _TrainSceneBackdrop();

  @override
  Widget build(BuildContext context) {
    return ClipRRect(
      borderRadius: BorderRadius.circular(16),
      child: Stack(
        children: <Widget>[
          Container(
            decoration: const BoxDecoration(
              gradient: LinearGradient(
                begin: Alignment.topCenter,
                end: Alignment.bottomCenter,
                colors: <Color>[
                  Color(0xFFBFE5F7),
                  Color(0xFFDFF2FB),
                  Color(0xFFA8D98C),
                  Color(0xFF7FBE62),
                ],
                stops: <double>[0.0, 0.58, 0.58, 1.0],
              ),
            ),
          ),
          Positioned(
            top: 12,
            right: 16,
            child: Container(
              width: 18,
              height: 18,
              decoration: BoxDecoration(
                color: const Color(0xFFFFD25A),
                shape: BoxShape.circle,
                boxShadow: <BoxShadow>[
                  BoxShadow(
                    color: const Color(0xFFFFD25A).withOpacity(0.55),
                    blurRadius: 10,
                  ),
                ],
              ),
            ),
          ),
          const Positioned(top: 10, left: 12, child: _SceneCloud()),
          const Positioned(top: 14, left: 44, child: _SceneCloud(width: 16)),
          const Positioned(top: 12, right: 44, child: _SceneCloud(width: 18)),
          Positioned(
            left: -10,
            right: -10,
            bottom: 44,
            child: Row(
              children: List<Widget>.generate(2, (int index) {
                return Expanded(
                  child: Container(
                    height: index == 0 ? 28 : 34,
                    margin: EdgeInsets.only(left: index == 0 ? 0 : 8),
                    decoration: BoxDecoration(
                      color: const Color(0xFF8FB58C).withOpacity(0.90),
                      borderRadius: BorderRadius.circular(999),
                    ),
                  ),
                );
              }),
            ),
          ),
          Positioned(
            left: 0,
            right: 0,
            bottom: 14,
            child: Container(
              height: 5,
              color: const Color(0xFF6B4A2B),
            ),
          ),
          for (int i = 0; i < 7; i++)
            Positioned(
              left: i * 26.0,
              bottom: 10,
              child: Transform(
                transform: Matrix4.skewX(-0.25),
                child: Container(
                  width: 15,
                  height: 8,
                  decoration: BoxDecoration(
                    color: const Color(0xFF8C6A45),
                    borderRadius: BorderRadius.circular(1.5),
                  ),
                ),
              ),
            ),
        ],
      ),
    );
  }
}

class _SceneCloud extends StatelessWidget {
  const _SceneCloud({this.width = 18});

  final double width;

  @override
  Widget build(BuildContext context) {
    return Container(
      width: width,
      height: width * 0.45,
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(999),
      ),
    );
  }
}
