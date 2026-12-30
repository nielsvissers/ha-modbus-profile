# ha-modbus-profiles

Nederlandstalige repository voor Modbus-profielen die gebruikt kunnen worden in Home Assistant.

## Doel

Dit project verzamelt en onderhoudt Modbus-profielen voor apparaten en integraties. De profielen worden bedoeld om de configuratie en het uitlezen van Modbus-apparaten in Home Assistant eenvoudiger en consistenter te maken.

## Status

Het project bevindt zich in ontwikkeling. Gebruik een profiel alleen nadat je de configuratie en de communicatieparameters zorgvuldig hebt gecontroleerd voor jouw apparaat.

## Gebruik

1. Controleer of het gewenste profiel geschikt is voor jouw apparaat en firmwareversie.
2. Vergelijk de registers, datatypes, schaalfactoren, eenheden en communicatie-instellingen met de documentatie van de fabrikant.
3. Voeg het profiel toe aan de betreffende Home Assistant- of Modbus-configuratie.
4. Test eerst in een gecontroleerde omgeving en voer daarna eventueel een volledige installatie uit.

De exacte installatie- en configuratiestappen kunnen per profiel verschillen. Raadpleeg daarom ook de bestanden en documentatie die bij het betreffende profiel horen.

## Testen

De profielen en wijzigingen worden getest op eigen toestellen. Deze tests hebben als doel om de communicatie, registers en ontvangen waarden in de praktijk te controleren.

Een succesvolle test op een eigen apparaat is geen garantie dat een profiel ook op elk ander exemplaar, elke firmwareversie of elke installatie werkt. Controleer daarom altijd de fabrikantdocumentatie en test wijzigingen eerst op een veilige manier.

## Ontwikkeling en AI

AI wordt gebruikt als hulpmiddel tijdens de development, onder andere voor het opstellen van code, configuratie, documentatie en tests.

De gegenereerde code wordt op high-level nagelezen. Daarbij wordt gecontroleerd of de structuur, logica, configuratie en veiligheid in grote lijnen kloppen. AI-output wordt niet automatisch als correct beschouwd en kan fouten, onvolledigheden of ongepaste aannames bevatten.

## Veiligheid en verantwoord gebruik

- Maak altijd een back-up van je Home Assistant-configuratie.
- Gebruik eerst een testinstallatie of een niet-kritieke omgeving.
- Controleer registeradressen, datatypes, bytevolgorde, eenheden en schaalfactoren.
- Voorkom dat onbedoelde writes of wijzigingen worden uitgevoerd op kritische apparaten.
- Raadpleeg bij twijfel de documentatie van de fabrikant of een bevoegde installateur.

## Bijdragen

Bijdragen zijn welkom. Voeg bij een wijziging waar mogelijk toe:

- het apparaat en de firmwareversie waarop getest is;
- de gebruikte Modbus-instellingen;
- de bron of documentatie van registergegevens;
- een korte beschrijving van de wijziging;
- eventuele beperkingen of bekende problemen.

## Disclaimer

Dit project wordt geleverd zoals het is, zonder garantie op juistheid of geschiktheid voor een specifiek apparaat. Gebruik is op eigen verantwoordelijkheid. De auteurs en bijdragers zijn niet aansprakelijk voor schade, dataverlies, onjuiste metingen of onverwachte werking als gevolg van het gebruik van deze profielen.