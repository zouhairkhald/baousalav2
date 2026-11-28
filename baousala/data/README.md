# Baousala data files

Put your real data files in this folder. The app reads them automatically (restart not needed, just refresh the page).
Use commas between columns, and keep the first row (the column names) exactly as written below.

## offices.csv  (used by Ask Baousala and the Campus map)

name,type,building,room,email,phone,handles,hours,website,notes

- name: the office's full name, or the professor's name
- type: office, professor, service or dining
- building: the building name, written EXACTLY like in buildings.csv
- room: room number
- email, phone: official contact (leave empty if unknown)
- handles: what students come to this office for, in plain words (the AI reads this column to pick the right office)
- hours, website, notes: optional (leave empty if unknown). Several emails go in one cell separated by ";"

Professors: from AUI's official faculty pages (aui.ma/faculty), imported with `py tools/import_faculty.py`.
Sources of offices.csv and safety.md: the AUI Academic Catalog 2025-2026 (file dated Nov 04), the AUI Student
Handbook 2026-2027 (as of July 29, sent by FYE on 17 Sep 2026), official office email addresses seen in Outlook,
and building/room locations given by the team. Empty cells = not found yet, still to collect.

If a value contains a comma, put it between double quotes: "ID cards, lost cards"

## buildings.csv  (used by the Campus map)

building,latitude,longitude

- latitude, longitude: right-click the building in Google Maps, click the numbers to copy them (e.g. 33.53, -5.10)
- First version (27 Nov 2026) taken from Google Maps places whose name matches the building exactly
  ("AUI Building 1", "Al Akhawayn University Building 4", "Building 8/B", "Building 9", "Al Akhawayn University
  Building 10", "Building 14", "Al Akhawayn University Health Center" at address "26, Ifrane", "Aui Building 38",
  "AUI building 39", "Al Akhawayn University Mohammed VI Library"), then "Al Akhawayn University Building 11: School of
  Business and Administration", "Al Akhawayn University Building 17", "AUI building 27", "AUI building 59",
  "AUI main gate", "Al Akhawayn University Student Center Building", "Al Akhawayn University Fitness Center",
  "AUI Downtown Residence". Still missing (not named on Google Maps): Buildings 2, 3, 6, 7, 33, 58 and 63.
  Left out on purpose: Building 56 (two Google pins ~2 km apart) and Building 24 (pin ~2.5 km from campus).
  Check all pins on campus when possible.

## safety.md  (used by the Safety page)

Normal text: campus security's official phone number and the steps to follow when someone is sick or injured.

## reports.csv

Created automatically by Speak up. Don't create it yourself.
