"""Half-hour event, clipping, independent pulses and festive date regressions."""
def exercise(env, clock):
    graphics = env['graphics']
    width = env['WIDTH']
    rows = env['RAINBOW_ROWS']
    assert len(rows) == width and rows[0] == rows[-1] == 63
    assert list(rows) == list(reversed(rows)) and min(rows) == 1
    saved = {name: env[name] for name in ('local_time_parts', 'is_daylight', 'is_after_sunset', 'draw_pixel_text')}
    original_cache = dict(env['LOCAL_TIME_CACHE'])
    parts = [2026, 10, 1, 12, 0, 0, 3, 274]
    env['local_time_parts'] = lambda: tuple(parts)
    env['is_daylight'] = lambda _: True
    env['is_after_sunset'] = lambda _: False
    data = env['get_demo_weather']()
    event = env['RAINBOW']
    try:
        event.update(start_ms=None, last_key=None)
        graphics.clear()
        env['draw_day_rainbow'](data, 1000)
        assert event['start_ms'] == 1000 and not graphics.rects
        cache_sizes = tuple(len(cache) for cache in env['PEN_CACHE'])
        env['draw_day_rainbow'](data, 1375)
        assert tuple(len(cache) for cache in env['PEN_CACHE']) == cache_sizes
        graphics.clear()
        parts[5] = 1
        env['draw_day_rainbow'](data, 1750)
        assert graphics.rects
        assert all(0 <= x and x + w <= width and 0 <= y < 64 and h == 1
                   for x, y, w, h in graphics.rects)
        assert (0, 63, 1, 1) in graphics.rects and (width - 1, 63, 1, 1) in graphics.rects
        assert any(x <= width // 2 < x + w and y == 1 for x, y, w, h in graphics.rects)
        if width > 64:
            assert any(x <= 64 < x + w for x, y, w, h in graphics.rects)
        env['draw_day_rainbow'](data, 7000)
        assert event['start_ms'] is None
        env['draw_day_rainbow'](data, 7100)
        assert event['start_ms'] is None  # Same slot never replays.
        parts[4:6] = [30, 15]
        env['draw_day_rainbow'](data, 8000)
        assert event['start_ms'] is None
        parts[5] = 6  # Slow fetch near the half-hour may still trigger once.
        env['draw_day_rainbow'](data, 9000)
        assert event['start_ms'] == 9000
        graphics.clear()
        event['start_ms'] = (1 << 30) - 1000
        env['draw_day_rainbow'](data, 500)
        assert graphics.rects  # Monotonic wrap remains safe.
        env['is_daylight'] = lambda _: False
        graphics.clear()
        env['draw_day_rainbow'](data, 600)
        assert event['start_ms'] is None and not graphics.rects
        env['is_after_sunset'] = lambda _: True
        parts[3:6] = [0, 0, 0]
        env['ABDUCTION'].update(active=False, last_key=None)
        env['update_abduction'](data, 1000)
        assert env['ABDUCTION']['active']  # Original nighttime event retained.

        # Exercise real changes across consecutive frames, by day and by night.
        env['ABDUCTION']['active'] = False
        records = []
        original = saved['draw_pixel_text']
        def record(*args, **kwargs):
            records.append((args[0], args[3]))
            return original(*args, **kwargs)
        env['draw_pixel_text'] = record
        for night in (False, True):
            env['LOCAL_TIME_CACHE']['night'] = night
            env['LOCAL_TIME_CACHE']['clock_text'] = '12:34'
            readings = dict(data, min_temperature_c=10, max_temperature_c=20, temperature_c=15)
            pulses = env['PulseTracker']()
            def render(now_ms):
                records.clear()
                env['draw_weather'](readings, now_ms, pulses)
                pens = {text: pen for text, pen in records}
                return pens['MIN'], pens['MAX'], pens[env['get_clock_parts']()[0]]
            baseline = render(10000)
            assert baseline[0] == baseline[1] == baseline[2]
            env['LOCAL_TIME_CACHE']['clock_text'] = '12:35'
            render(11000)
            clock_change = render(11300)
            assert clock_change[2] != baseline[2], 'Clock must still pulse on a minute change'
            assert clock_change[:2] == baseline[:2], 'Clock pulse must not affect MIN/MAX labels'
            assert render(13000) == baseline
            readings['min_temperature_c'] = 9
            render(14000)
            minimum_change = render(14300)
            assert minimum_change[0] != baseline[0], 'MIN should pulse with its value'
            assert minimum_change[1:] == baseline[1:]
            assert render(16000) == baseline
            readings['max_temperature_c'] = 21
            render(17000)
            maximum_change = render(17300)
            assert maximum_change[1] != baseline[1], 'MAX should pulse with its value'
            assert maximum_change[0] == baseline[0] and maximum_change[2] == baseline[2]
            assert render(19000) == baseline
            readings['temperature_c'] = 16
            render(20000)
            assert render(20300) == baseline, 'Main temperature must not pulse MIN/MAX labels'
            assert pulses.amount('temperature', 20300) > 0

        # Automatic Christmas mode includes all of 6 January, in local time.
        for year, month, day, hour, minute, second, festive in (
            (2026, 11, 30, 23, 59, 59, False),
            (2026, 12, 1, 0, 0, 0, True),
            (2026, 12, 31, 23, 59, 59, True),
            (2027, 1, 1, 0, 0, 0, True),
            (2027, 1, 6, 12, 0, 0, True),
            (2027, 1, 6, 23, 59, 59, True),
            (2027, 1, 7, 0, 0, 0, False),
            (2027, 1, 14, 12, 0, 0, False),
        ):
            epoch = clock.mktime((year, month, day, hour, minute, second, 0, 0))
            env['update_local_time_cache'](epoch)
            assert env['LOCAL_TIME_CACHE']['festive'] == festive, (year, month, day, hour)
    finally:
        env.update(saved)
        env['LOCAL_TIME_CACHE'].update(original_cache)
        event.update(start_ms=None, last_key=None)
        env['ABDUCTION']['active'] = False
    print('Rainbow, independent clock/MIN/MAX pulses and 6 January cutoff OK')
