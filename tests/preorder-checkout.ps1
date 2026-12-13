$html = Get-Content -Raw (Join-Path $PSScriptRoot '..\index.html')

$required = @(
    'class="plans"',
    'Pay in full',
    'Reserve with a deposit',
    '$39.90',
    '$199.90',
    'buy_btn_1TuGBLHoabhlm1T9Gvl6SOIo',
    'buy_btn_1TuGD9Hoabhlm1T9JM0NXBBL',
    'https://js.stripe.com/v3/buy-button.js',
    'value="card"',
    'functions/v1/card-on-file',
    'powered by <b>Stripe</b>'
)

foreach ($text in $required) {
    if (-not $html.Contains($text)) {
        throw "Missing preorder checkout markup: $text"
    }
}

$legacyPattern = '(?i)shop' + 'ify|myshop' + 'ify'
if ($html -match $legacyPattern) {
    throw 'Legacy checkout remnants found in index.html.'
}

'Preorder checkout markup verified.'
