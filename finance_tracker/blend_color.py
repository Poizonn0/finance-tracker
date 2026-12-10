def blend_color(start, end, progress):
    channels = []
    for offset in (1, 3, 5):
        first = int(start[offset:offset + 2], 16)
        last = int(end[offset:offset + 2], 16)
        channels.append(round(first + (last - first) * progress))
    return "#{:02X}{:02X}{:02X}".format(*channels)
