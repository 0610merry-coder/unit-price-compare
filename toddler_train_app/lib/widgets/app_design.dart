import 'package:flutter/material.dart';

class TrainAppPalette {
  static const Color cream = Color(0xFFF8F1DF);
  static const Color softCream = Color(0xFFFFF6E5);
  static const Color sky = Color(0xFFCDEAFB);
  static const Color peach = Color(0xFFFFE9B8);
  static const Color grass = Color(0xFF7FCB6E);
  static const Color darkGrass = Color(0xFF4FA357);
  static const Color navy = Color(0xFF1A2740);
  static const Color navySoft = Color(0xFF2D4A7B);
  static const Color realBg = Color(0xFF0E1824);
  static const Color realPanel = Color(0xFF101824);
  static const Color red = Color(0xFFE84545);
  static const Color redShadow = Color(0xFFB32A2A);
  static const Color amber = Color(0xFFFFB347);
  static const Color amberShadow = Color(0xFFD1791F);
  static const Color green = Color(0xFF55B84B);
  static const Color greenShadow = Color(0xFF2E7D32);
  static const Color blue = Color(0xFF3A6FB8);
  static const Color blueShadow = Color(0xFF1E4A85);
  static const Color cyan = Color(0xFF6EC4FF);
  static const Color border = Color(0xFFE5DCC8);
  static const Color warmBorder = Color(0xFFF8DEA9);
}

List<BoxShadow> raisedShadow(
  Color shadowColor, {
  double offsetY = 6,
  double blur = 14,
  double opacity = 0.24,
}) {
  return <BoxShadow>[
    BoxShadow(
      color: shadowColor.withOpacity(opacity),
      offset: Offset(0, offsetY),
      blurRadius: blur,
    ),
  ];
}

class RoundedPanel extends StatelessWidget {
  const RoundedPanel({
    super.key,
    required this.child,
    this.color = Colors.white,
    this.padding = const EdgeInsets.all(16),
    this.radius = 22,
    this.borderColor = TrainAppPalette.border,
    this.borderWidth = 0,
    this.shadows,
  });

  final Widget child;
  final Color color;
  final EdgeInsetsGeometry padding;
  final double radius;
  final Color borderColor;
  final double borderWidth;
  final List<BoxShadow>? shadows;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: padding,
      decoration: BoxDecoration(
        color: color,
        borderRadius: BorderRadius.circular(radius),
        border: borderWidth == 0
            ? null
            : Border.all(
                color: borderColor,
                width: borderWidth,
              ),
        boxShadow: shadows ??
            <BoxShadow>[
              BoxShadow(
                color: Colors.black.withOpacity(0.06),
                blurRadius: 12,
                offset: const Offset(0, 4),
              ),
            ],
      ),
      child: child,
    );
  }
}

class CircleIconChip extends StatelessWidget {
  const CircleIconChip({
    super.key,
    required this.icon,
    this.size = 46,
    this.backgroundColor = Colors.white,
    this.foregroundColor = TrainAppPalette.navySoft,
    this.onTap,
  });

  final IconData icon;
  final double size;
  final Color backgroundColor;
  final Color foregroundColor;
  final VoidCallback? onTap;

  @override
  Widget build(BuildContext context) {
    final child = Container(
      width: size,
      height: size,
      decoration: BoxDecoration(
        color: backgroundColor,
        shape: BoxShape.circle,
        boxShadow: <BoxShadow>[
          BoxShadow(
            color: Colors.black.withOpacity(0.10),
            blurRadius: 10,
            offset: const Offset(0, 4),
          ),
        ],
      ),
      child: Icon(
        icon,
        color: foregroundColor,
        size: size * 0.50,
      ),
    );

    if (onTap == null) {
      return child;
    }

    return Material(
      color: Colors.transparent,
      child: InkWell(
        onTap: onTap,
        customBorder: const CircleBorder(),
        child: child,
      ),
    );
  }
}

class LargeKidButton extends StatelessWidget {
  const LargeKidButton({
    super.key,
    required this.label,
    required this.icon,
    required this.color,
    required this.shadowColor,
    required this.onPressed,
    this.height = 88,
    this.fontSize = 28,
    this.width,
  });

  final String label;
  final IconData icon;
  final Color color;
  final Color shadowColor;
  final VoidCallback? onPressed;
  final double height;
  final double fontSize;
  final double? width;

  @override
  Widget build(BuildContext context) {
    return SizedBox(
      width: width,
      height: height,
      child: ElevatedButton.icon(
        onPressed: onPressed,
        icon: Icon(icon, size: fontSize + 8),
        label: FittedBox(
          fit: BoxFit.scaleDown,
          child: Text(label),
        ),
        style: ElevatedButton.styleFrom(
          backgroundColor: color,
          disabledBackgroundColor: color.withOpacity(0.45),
          foregroundColor: Colors.white,
          elevation: 0,
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(height * 0.30),
          ),
          shadowColor: Colors.transparent,
          textStyle: TextStyle(
            fontSize: fontSize,
            fontWeight: FontWeight.w900,
          ),
        ).copyWith(
          shadowColor: WidgetStateProperty.all(Colors.transparent),
        ),
      ),
    );
  }
}

class ModePillButton extends StatelessWidget {
  const ModePillButton({
    super.key,
    required this.label,
    required this.icon,
    required this.color,
    required this.shadowColor,
    required this.enabled,
    required this.onPressed,
  });

  final String label;
  final IconData icon;
  final Color color;
  final Color shadowColor;
  final bool enabled;
  final VoidCallback onPressed;

  @override
  Widget build(BuildContext context) {
    return AnimatedOpacity(
      duration: const Duration(milliseconds: 180),
      opacity: enabled ? 1 : 0.50,
      child: Container(
        height: 62,
        decoration: BoxDecoration(
          color: enabled ? color : const Color(0xFFD6C9A9),
          borderRadius: BorderRadius.circular(31),
          boxShadow: <BoxShadow>[
            BoxShadow(
              color: (enabled ? shadowColor : Colors.black).withOpacity(0.30),
              offset: const Offset(0, 5),
              blurRadius: 10,
            ),
          ],
        ),
        child: Material(
          color: Colors.transparent,
          child: InkWell(
            onTap: enabled ? onPressed : null,
            borderRadius: BorderRadius.circular(31),
            child: Padding(
              padding: const EdgeInsets.symmetric(horizontal: 12),
              child: Row(
                mainAxisAlignment: MainAxisAlignment.center,
                children: <Widget>[
                  Icon(
                    icon,
                    color: Colors.white,
                    size: 22,
                  ),
                  const SizedBox(width: 6),
                  Flexible(
                    child: FittedBox(
                      fit: BoxFit.scaleDown,
                      child: Text(
                        label,
                        style: const TextStyle(
                          color: Colors.white,
                          fontSize: 18,
                          fontWeight: FontWeight.w900,
                        ),
                      ),
                    ),
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}

class DotBoard extends StatelessWidget {
  const DotBoard({
    super.key,
    required this.topLabel,
    required this.mainText,
    this.bottomText,
    this.width = 150,
  });

  final String topLabel;
  final String mainText;
  final String? bottomText;
  final double width;

  @override
  Widget build(BuildContext context) {
    return Container(
      width: width,
      padding: const EdgeInsets.fromLTRB(12, 8, 12, 8),
      decoration: BoxDecoration(
        color: const Color(0xFF120A02),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(
          color: const Color(0xFF3A2610),
          width: 2,
        ),
        boxShadow: <BoxShadow>[
          BoxShadow(
            color: Colors.black.withOpacity(0.45),
            blurRadius: 10,
            offset: const Offset(0, 4),
          ),
        ],
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        mainAxisSize: MainAxisSize.min,
        children: <Widget>[
          Text(
            topLabel,
            style: const TextStyle(
              color: TrainAppPalette.amber,
              fontSize: 10,
              fontWeight: FontWeight.w900,
              letterSpacing: 1.0,
            ),
          ),
          const SizedBox(height: 4),
          Text(
            mainText,
            maxLines: 1,
            overflow: TextOverflow.ellipsis,
            style: const TextStyle(
              color: TrainAppPalette.amber,
              fontSize: 20,
              fontWeight: FontWeight.w900,
              letterSpacing: 1.5,
              fontFamily: 'monospace',
              height: 1.0,
            ),
          ),
          if (bottomText != null) ...<Widget>[
            const SizedBox(height: 4),
            Text(
              bottomText!,
              style: const TextStyle(
                color: TrainAppPalette.amber,
                fontSize: 9,
                fontWeight: FontWeight.w700,
                letterSpacing: 1.0,
              ),
            ),
          ],
        ],
      ),
    );
  }
}

class MiniDial extends StatelessWidget {
  const MiniDial({
    super.key,
    required this.label,
    required this.value,
    required this.unit,
    required this.valueColor,
  });

  final String label;
  final String value;
  final String unit;
  final Color valueColor;

  @override
  Widget build(BuildContext context) {
    return Container(
      width: 94,
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 6),
      decoration: BoxDecoration(
        color: TrainAppPalette.realBg.withOpacity(0.76),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(
          color: const Color(0xFF2A3A58),
          width: 1.5,
        ),
      ),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: <Widget>[
          Text(
            label,
            style: const TextStyle(
              color: Color(0xFF9AB0CC),
              fontSize: 10,
              fontWeight: FontWeight.w700,
            ),
          ),
          const SizedBox(height: 2),
          Text(
            value,
            style: TextStyle(
              color: valueColor,
              fontSize: 24,
              fontWeight: FontWeight.w900,
              fontFamily: 'monospace',
              height: 1.0,
            ),
          ),
          const SizedBox(height: 2),
          Text(
            unit,
            style: const TextStyle(
              color: Color(0xFF9AB0CC),
              fontSize: 9,
              fontWeight: FontWeight.w600,
            ),
          ),
        ],
      ),
    );
  }
}

class LevelMeter extends StatelessWidget {
  const LevelMeter({
    super.key,
    required this.label,
    required this.level,
    required this.max,
    required this.color,
    required this.prefix,
  });

  final String label;
  final int level;
  final int max;
  final Color color;
  final String prefix;

  @override
  Widget build(BuildContext context) {
    return Expanded(
      child: RoundedPanel(
        color: Colors.black.withOpacity(0.30),
        borderColor: const Color(0xFF2A3A58),
        borderWidth: 1.5,
        radius: 14,
        padding: const EdgeInsets.fromLTRB(10, 8, 10, 10),
        shadows: const <BoxShadow>[],
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          mainAxisSize: MainAxisSize.min,
          children: <Widget>[
            Row(
              children: <Widget>[
                Expanded(
                  child: Text(
                    label,
                    style: const TextStyle(
                      color: Color(0xFF9AB0CC),
                      fontSize: 10,
                      fontWeight: FontWeight.w700,
                    ),
                  ),
                ),
                Text(
                  '$prefix$level',
                  style: TextStyle(
                    color: color,
                    fontSize: 13,
                    fontWeight: FontWeight.w900,
                    fontFamily: 'monospace',
                  ),
                ),
              ],
            ),
            const SizedBox(height: 6),
            Row(
              children: List<Widget>.generate(max, (int index) {
                final bool active = index < level;
                return Expanded(
                  child: Container(
                    height: 12,
                    margin: EdgeInsets.only(right: index == max - 1 ? 0 : 3),
                    decoration: BoxDecoration(
                      color: active ? color : Colors.white.withOpacity(0.08),
                      borderRadius: BorderRadius.circular(3),
                      boxShadow: active
                          ? <BoxShadow>[
                              BoxShadow(
                                color: color.withOpacity(0.40),
                                blurRadius: 8,
                              ),
                            ]
                          : null,
                    ),
                  ),
                );
              }),
            ),
          ],
        ),
      ),
    );
  }
}
