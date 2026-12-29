# SpamBlockSA v1.5 — Release Notes
- **Android CallScreeningService API Fix:** Verified `BIND_SCREENING_SERVICE` manifest registration and auto-synced all 129 blocked numbers + 66 safe numbers to `SharedPreferences` immediately on launch.
- **Safe List Category Saving Fix:** Fixed `state.customSpam` initialization so both single (`Allow Always`) and multi-contact (`Add Selected to Group`) additions save immediately into any of the 6 contact categories.
