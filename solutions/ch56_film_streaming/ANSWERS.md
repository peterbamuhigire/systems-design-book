# Chapter 56 answer key: Streaming service for local films

## Lab steps

- **Step 2.** With room for 300 of 3,000 films and 10 new releases tomorrow, a region's servers serve 74.8% of views by copying films in on demand (but every miss is a copy at peak time), 54.6% when filled overnight with yesterday's national top 300, 57.1% with the region's own top 300, and 81.8% with the region's top 290 plus the 10 releases. In a city with 4 servers of 1,000 streams each and 3,600 concurrent streams, sending each viewer to the nearest server sends 851 streams to the origin (the nearest server is full or lacks the film); the least-loaded server with the film, 690 (films outside the 300); splitting 1,200 films across the servers by hash, 900 (the hottest films overload their one server); copying the top 60 to every server and splitting the rest, 259, with 1,020 films in the city.
- **Step 3.** With `--capacity 600 --streams 3000`: regional+releases serves 87.9% of views and on-demand 83.0%; in the city, hot-everywhere sends 53 streams to the origin with 2,220 films available, against 391 for least-loaded with 600.

## Recall

1. Copying the films a region is expected to watch onto its servers overnight, when links are idle and cheap, using yesterday's regional views plus known releases.
2. A film that is not on the region's servers comes from the origin over the backbone at peak time, slower and dearer; a filled server can serve it locally.
3. Choosing, for each viewer, a server that has the film and spare capacity, preferring a near one; it balances load and lets servers in a city hold different films.

## Apply

4. Two copies: 967 / 2 = 483.5, about 484 streams each; all four: 967 / 4 = 241.75, about 242 each. A server that carries 766 streams of other films (1,733 - 967) then carries 1,250 with two copies, which is over 1,000, and 1,008 with four, which is still 8 over. Copying the top film everywhere is not enough on its own here; the next hottest films must be copied too (Extend 6 compares sets of 20, 60 and 150 films).

## Extend the lab

5. Measured with `python -m solutions.ch56_film_streaming.extensions`: with 150, 300 and 600 films a server, on-demand caching serves 66.6%, 74.8% and 83.0% of views and regional+releases fill 75.4%, 81.8% and 87.9%. The forecast is worth about as much as doubling the disk. Without the 10 releases the forecast fails: at 300 films the regional top 300 serves 57.1% (Table 56.2), below on-demand caching at 74.8%, because yesterday's views cannot include films that were not yet released.
6. Measured: copying the top 20, 60 or 150 films to every server sends 219, 259 and 372 streams to the origin, with 1,140, 1,020 and 750 films in the city. Here a small hot set does best: replicate only the films that overload one server.
7. Measured: the overnight fill copies 200 GB across the five regions (50 films that changed, at 4 GB each); on-demand caching copies 252,112 GB at peak time, because every miss evicts a film that is soon wanted again. Filling at night moves a thousandth of the data, when it is cheapest.

## Diagnose

8. Yesterday's views contain nothing about films that did not exist yet. A new release has no history, so the fill leaves it off the servers and every first viewer is sent to the origin at peak time. Without the 10 releases the regional top 300 serves 57.1%, below plain on-demand caching (Extend 5). Add the known releases to the fill list.

## Interview question

9. Films are encoded once into a bitrate ladder (Chapter 49) and stored at the origin. Servers placed inside internet providers in each region are filled each night from a forecast of regional demand plus scheduled releases. A steering service answers each play request with a ranked list of servers that hold the film and have capacity, preferring the viewer's network; the player falls back down the list, then to the origin. Popular films are on every server in a city; the long tail is split across them. Viewing data feeds the next night's forecast and recommendations (Chapter 50), and downloads for offline viewing on Wi-Fi help viewers on expensive mobile data.

## Write your own

10. A good answer contains: (a) requests a day for the popular item, other requests at each branch and what a branch can serve; (b) the load of the busiest branch in both cases; (c) one known coming event that yesterday's figures do not show.

Sample: a health network has 3 clinics, each able to serve 50 people a day. Tomorrow 60 people want a malaria test, and each clinic has 20 other visitors. With tests at one clinic, that clinic is asked for 60 + 20 = 80, which is 30 too many. With tests at all three, each is asked for 20 + 20 = 40. A school health day tomorrow would add requests that no past day shows.

The common mistake is to copy everything to every branch. Only the item that overloads one branch needs copying; rarely wanted items can stay in one place.
