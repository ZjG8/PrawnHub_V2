## Emergency Action Dialog – Update Labels

Update the existing "Choose emergency action" dialog.

Change the displayed options as follows:

| New displayed label | Existing ESP32 command |
|---|---|
| Turn Filter ON | Turn aerator ON |
| Turn Salt Water ON | Turn filter ON |
| Turn Fresh Water ON | Turn pump 1 ON |
| Turn Drain Water ON | Turn pump 2 ON |

The dialog should display:

**Choose emergency action**

1. Turn Filter ON
2. Turn Salt Water ON
3. Turn Fresh Water ON
4. Turn Drain Water ON
5. CANCEL

### Important implementation requirements

- Change the displayed text only.
- Preserve the exact existing Firebase command values and ESP32 command mapping.
- Do not rename Firebase nodes.
- Do not change GPIO assignments or Arduino firmware.
- Do not change the existing emergency action execution logic.
- Ensure each new label triggers its corresponding original command.
- Keep the existing confirmation, status feedback, and error handling.
- Reuse the existing Emergency Action dialog and move its access point to Settings as previously requested.
- Do not create duplicate emergency command implementations.

After implementation, verify each of the four options against its original command mapping.