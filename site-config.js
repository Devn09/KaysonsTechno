/*
  Public website integration settings. SETUP_EMAILJS_ANALYTICS.md explains each value.
  While the EmailJS values are empty, the enquiry form prepares an email for the visitor to send.
  Once they are filled in, the form sends the enquiry itself, and the captcha is shown.
  These are public keys, made to be used in a browser; never place a private key or a password here.
*/
window.KAYSONS_SITE_CONFIG = Object.freeze({
  emailjs: Object.freeze({
    publicKey: "",
    serviceId: "",
    templateId: "",
  }),
  recaptcha: Object.freeze({
    siteKey: "",
  }),
  analytics: Object.freeze({
    measurementId: "",
  }),
});
