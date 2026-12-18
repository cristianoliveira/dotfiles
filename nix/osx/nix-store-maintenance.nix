{ config, ... }:

let
  nixBin = "${config.nix.package}/bin";
  systemProfile = "/nix/var/nix/profiles/system";
in {
  launchd.daemons.nix-store-maintenance = {
    script = ''
      set -eu

      ${nixBin}/nix-env --profile ${systemProfile} --delete-generations +20
      exec ${nixBin}/nix-store --gc --quiet
    '';

    serviceConfig = {
      StartCalendarInterval = {
        Weekday = 1;
        Hour = 4;
        Minute = 0;
      };
      StandardOutPath = "/var/log/nix-store-maintenance.log";
      StandardErrorPath = "/var/log/nix-store-maintenance.log";
    };
  };
}
