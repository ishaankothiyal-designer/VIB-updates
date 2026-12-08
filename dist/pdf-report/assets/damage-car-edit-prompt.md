# Damage car asset

Built-in imagegen edit of the user-supplied annotated top-view car screenshot. The cleaned transparent raster is damage-car-top-view.png. Report labels and leader lines are live SVG text/shapes in report_graphics.py.

## Final prompt

Use case: precise-object-edit. Edit target: the supplied top-down automotive diagram. Create a clean isolated bitmap asset of ONLY the exact car shown, viewed directly from above, front facing LEFT and rear facing RIGHT. Remove ALL surrounding text labels, colored status badges, leader/connector lines, and dark annotation dots, including their portions crossing the car. Preserve the car's outline, doors, mirrors, bonnet, roof, sunroof, windows and light technical drawing style and horizontal proportions as closely as possible. Use fine grey-blue outlines on a white car body, very pale blue-grey windows (no purple fills). No damage markings, no text, no shadows, no extra elements. Transparent background outside the car. Center the whole car fully visible with minimal even transparent padding. High-resolution crisp line art suitable for an A4 vehicle-history report.
