function getMerchantLogo(merchant) {

    if (!merchant) {
        return null;
    }

    let name = merchant
        .trim()
        .toLowerCase()
        .replace(/[^a-z0-9]/g, '');

    const aliases = {
        youtubepremium: 'youtube',
        gpay: 'googlepay',
        googlepayindia: 'googlepay',
        spotifypremium: 'spotify'
    };

    const logos = [
        'spotify',
        'flipkart',
        'swiggy',
        'netflix',
        'zomato',
        'uber',
        'apple',
        'googlepay',
        'phonepe',
        'paytm',
        'paypal',
        'airtel',
        'jio',
        'bigbasket',
        'starbucks',
        'airbnb',
        'bookmyshow',
        'youtube',
        'googleplay',
        'mcdonalds'
    ];

    name = aliases[name] || name;
        
    
    // Merchant logos with different file formats
        const customLogos = {
        amazon: 'amazon.png',
        irctc: 'irctc.svg',
        myntra: 'myntra.jpg',
        ola: 'ola.png',
        rapido: 'rapido.png',
        blinkit: 'blinkit.png',
        zepto: 'zepto.png'
    };

    if (Object.hasOwn(customLogos, name)) {
        return `/static/images/merchants/${customLogos[name]}`;
    }

    if (logos.includes(name)) {
        return `/static/images/merchants/${name}.svg`;
    }

    return null;
}
// Smart Merchant Category Suggestions

function getSuggestedCategory(merchant) {

    if (!merchant) {
        return null;
    }

    const name = merchant
        .trim()
        .toLowerCase()
        .replace(/[^a-z0-9]/g, '');

    const merchantCategories = {

        // Subscriptions
        spotify: 'Subscriptions',
        spotifypremium: 'Subscriptions',
        netflix: 'Subscriptions',
        netflixpremium: 'Subscriptions',
        amazonprime: 'Subscriptions',
        primevideo: 'Subscriptions',
        youtubepremium: 'Subscriptions',
        hotstar: 'Subscriptions',
        sonyliv: 'Subscriptions',

        // Food
        swiggy: 'Food',
        zomato: 'Food',
        dominos: 'Food',
        kfc: 'Food',
        mcdonalds: 'Food',
        starbucks: 'Food',
        pizzahut: 'Food',

        // Shopping
        amazon: 'Shopping',
        flipkart: 'Shopping',
        myntra: 'Shopping',
        meesho: 'Shopping',
        ajio: 'Shopping',
        nykaa: 'Shopping',

        // Groceries
        blinkit: 'Groceries',
        zepto: 'Groceries',
        bigbasket: 'Groceries',
        instamart: 'Groceries',

        // Transport
        uber: 'Transport',
        ola: 'Transport',
        rapido: 'Transport',

        // Recharge
        airtel: 'Recharge',
        jio: 'Recharge',
        vodafone: 'Recharge',
        bsnl: 'Recharge',

        // Entertainment
        bookmyshow: 'Entertainment',
        pvr: 'Entertainment',
        inox: 'Entertainment',

        // Travel
        irctc: 'Travel',
        makemytrip: 'Travel',
        goibibo: 'Travel',
        airbnb: 'Travel',

        // Healthcare
        apollopharmacy: 'Healthcare',
        pharmeasy: 'Healthcare',
        netmeds: 'Healthcare',

        // Education
        udemy: 'Education',
        coursera: 'Education',
        unacademy: 'Education',

        // Fitness
        cultfit: 'Fitness'
    };

    return Object.hasOwn(merchantCategories, name)
        ? merchantCategories[name]
        : null;
}