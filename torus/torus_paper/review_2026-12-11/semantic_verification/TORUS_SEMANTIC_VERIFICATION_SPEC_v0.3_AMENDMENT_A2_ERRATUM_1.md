# Amendment A2, erratum 1

12 December 2026, written after fixture set v2 was hashed (23:36:31Z) and before any line of harness v2 was written.
No run has used A2.

Section 7 of A2 (`a0a3299b…`), first row of the table, reads "a symbol that occurs only in kinetic laws of reactions
removed because they change no dynamic species". The hashed expectation of `F10_inactive_exponent` assigns K3 to
`Bd2`, which is a product of the removed reaction `r3` and occurs in no kinetic law. The table was too narrow for the
provision it cites: K3 removes the reaction, and with it every symbol that occurs only in that reaction. Corrected
row:

| Omission | Provision |
| --- | --- |
| a symbol that occurs only in reactions removed because they change no dynamic species (in their kinetic laws, or as their reactants, products or modifiers) | K3 |

Nothing else in A2 changes. The fixture set and its expectations are not changed.
