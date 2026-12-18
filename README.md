# Sandia Purpose Productions

Separate public website. GitHub Actions publishes `public/` to GitHub Pages.

Foundation information and charitable giving remain at https://www.sandiapurpose.com/.

## Publish the reel

1. Add the finished MP4 to `public/assets/productions/reel.mp4`.
2. In `public/index.html`, set `data-reel-src="assets/productions/reel.mp4"` on the reel frame. The site shows the still and “Reel in progress” while this value is empty.
3. Push both changes to `main`. The existing Pages workflow publishes the update.
