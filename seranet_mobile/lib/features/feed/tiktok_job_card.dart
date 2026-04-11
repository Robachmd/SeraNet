import 'package:flutter/material.dart';

import '../../models/job_list_item.dart';

/// Full-viewport job card with horizontal swipe hints (TikTok-style vertical feed).
class TikTokJobCard extends StatefulWidget {
  const TikTokJobCard({
    super.key,
    required this.job,
    required this.hideSalary,
    required this.onOpen,
    required this.onQuickApply,
    required this.onSwipeRight,
    required this.onSwipeLeft,
  });

  final JobListItem job;
  final bool hideSalary;
  final VoidCallback onOpen;
  final VoidCallback onQuickApply;
  final VoidCallback onSwipeRight;
  final VoidCallback onSwipeLeft;

  @override
  State<TikTokJobCard> createState() => _TikTokJobCardState();
}

class _TikTokJobCardState extends State<TikTokJobCard> {
  double _dx = 0;

  String get _salary {
    if (widget.hideSalary) return 'Salary hidden';
    return widget.job.salaryDisplay;
  }

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return GestureDetector(
      onTap: widget.onOpen,
      onHorizontalDragUpdate: (d) => setState(() => _dx += d.delta.dx),
      onHorizontalDragEnd: (_) {
        if (_dx > 72) widget.onSwipeRight();
        if (_dx < -72) widget.onSwipeLeft();
        setState(() => _dx = 0);
      },
      child: AnimatedContainer(
        duration: const Duration(milliseconds: 120),
        margin: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
        transform: Matrix4.translationValues(_dx * 0.15, 0, 0),
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(20),
          gradient: LinearGradient(
            begin: Alignment.topLeft,
            end: Alignment.bottomRight,
            colors: [
              scheme.primaryContainer.withValues(alpha: 0.35),
              scheme.surfaceContainerHighest.withValues(alpha: 0.9),
            ],
          ),
          border: Border.all(color: scheme.outlineVariant.withValues(alpha: 0.4)),
        ),
        child: Stack(
          children: [
            if (_dx > 24)
              Positioned(
                left: 12,
                top: 0,
                bottom: 0,
                child: Center(
                  child: Icon(Icons.bookmark_add, size: 48, color: scheme.primary.withValues(alpha: 0.5)),
                ),
              ),
            if (_dx < -24)
              Positioned(
                right: 12,
                top: 0,
                bottom: 0,
                child: Center(
                  child: Icon(Icons.skip_next, size: 48, color: scheme.secondary.withValues(alpha: 0.5)),
                ),
              ),
            Padding(
              padding: const EdgeInsets.fromLTRB(20, 20, 20, 28),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  if (widget.job.isFeatured)
                    Padding(
                      padding: const EdgeInsets.only(bottom: 8),
                      child: Chip(
                        avatar: const Icon(Icons.star, size: 18),
                        label: const Text('Featured'),
                        visualDensity: VisualDensity.compact,
                      ),
                    ),
                  Text(
                    widget.job.title,
                    style: Theme.of(context).textTheme.headlineSmall?.copyWith(fontWeight: FontWeight.bold),
                  ),
                  const SizedBox(height: 8),
                  Text(widget.job.companyName, style: Theme.of(context).textTheme.titleMedium),
                  const SizedBox(height: 12),
                  Row(
                    children: [
                      Icon(Icons.place_outlined, size: 18, color: scheme.onSurfaceVariant),
                      const SizedBox(width: 6),
                      Expanded(child: Text(widget.job.location, style: Theme.of(context).textTheme.bodyLarge)),
                    ],
                  ),
                  const SizedBox(height: 8),
                  Text(_salary, style: Theme.of(context).textTheme.bodyLarge?.copyWith(fontWeight: FontWeight.w600)),
                  const Spacer(),
                  Wrap(
                    spacing: 8,
                    runSpacing: 8,
                    children: [
                      Chip(label: Text(widget.job.workMode.replaceAll('_', ' '))),
                      Chip(label: Text(widget.job.level)),
                    ],
                  ),
                  const SizedBox(height: 16),
                  Row(
                    children: [
                      Expanded(
                        child: FilledButton(
                          onPressed: widget.onQuickApply,
                          child: const Text('Quick apply'),
                        ),
                      ),
                      const SizedBox(width: 12),
                      IconButton.filledTonal(
                        onPressed: widget.onSwipeRight,
                        icon: const Icon(Icons.bookmark_add_outlined),
                      ),
                    ],
                  ),
                  const SizedBox(height: 8),
                  Text(
                    'Swipe right to save · left to skip',
                    style: Theme.of(context).textTheme.labelSmall?.copyWith(color: scheme.onSurfaceVariant),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}
