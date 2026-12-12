DAY = 24 * 60 * 60

daily_users = 1_000_000
links_per_user = 0.1
clicks_per_user = 10
peak_factor = 5
years = 5
bytes_per_link = 500

writes = daily_users * links_per_user / DAY
reads = daily_users * clicks_per_user / DAY
links = daily_users * links_per_user * 365 * years

print(f"writes per second: {writes:7.1f}  peak {writes * peak_factor:7.1f}")
print(f"reads per second:  {reads:7.1f}  peak {reads * peak_factor:7.1f}")
print(f"reads per write:   {reads / writes:7.0f}")
print(f"links in {years} years: {links:,.0f}")
print(f"storage: {links * bytes_per_link / 1e9:,.1f} GB")
print(f"7-character codes: {62 ** 7:,}")
