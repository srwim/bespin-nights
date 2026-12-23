<?php
declare(strict_types=1);

function population(int $minute): int {
    $hour = ($minute % 86400) / 3600;
    return (int) round(65 + 45 * cos(($hour - 2) * M_PI / 12) + 6 * sin($minute / 420));
}

// Sample ratio: some players have a second character online.
function accounts(int $characters): int {
    return (int) round($characters * 0.6);
}

$now = time();
$minute = $now - $now % 60;
$online = population($minute);
$peak = $online;
for ($i = 1; $i < 1440; ++$i) {
    $peak = max($peak, population($minute - $i * 60));
}

header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
echo json_encode([
    'name' => 'Bespin Nights', 'engine' => 'Core3', 'era' => 'Pre-CU',
    'simulated' => true, 'online' => $online,
    'accounts' => accounts($online), 'characters' => $online, 'peak' => $peak,
    'peakAccounts' => accounts($peak),
    'peakWindowHours' => 24, 'updated' => gmdate('c', $minute)
]), "\n";
