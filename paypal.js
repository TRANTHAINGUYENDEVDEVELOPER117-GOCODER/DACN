// Chạy: node --env-file=.env paypal.js
const axios = require('axios');

const CLIENT_ID = process.env.PAYPAL_CLIENT_ID;
const CLIENT_SECRET = process.env.PAYPAL_CLIENT_SECRET;

async function getPayPalToken() {
    try {
        const auth = Buffer.from(`${CLIENT_ID}:${CLIENT_SECRET}`).toString('base64');
        
        const response = await axios.post(
            'https://api-m.sandbox.paypal.com/v1/oauth2/token',
            'grant_type=client_credentials',
            {
                headers: {
                    'Authorization': `Basic ${auth}`,
                    'Content-Type': 'application/x-www-form-urlencoded'
                }
            }
        );

        return response.data.access_token;
    } catch (error) {
        console.error('Error getting PayPal token:', error.response?.data || error.message);
        throw error;
    }
}

// Test the function
getPayPalToken()
    .then(token => console.log('Token received successfully'))
    .catch(err => console.error('Failed to get token')); 