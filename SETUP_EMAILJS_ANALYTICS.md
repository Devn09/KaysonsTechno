# Sending enquiries directly, the captcha, and optional analytics

A website on GitHub Pages cannot send email by itself, so the enquiry form hands the message to EmailJS, which sends it from a mailbox you connect. Google reCAPTCHA keeps automated submissions out; EmailJS checks the captcha before it sends.

Until the values below are in `site-config.js`, the form still works: it prepares the enquiry as an email that the visitor sends from their own email application.

## 1. EmailJS

1. Create an account at emailjs.com and add an email service (the mailbox the enquiries are sent from). Note the **Service ID**.
2. Create an email template:
   - To: `sales@kaysonstechno.com`
   - Reply-To: `{{reply_to}}`
   - Subject: `{{subject}}`
   - Body: `{{summary}}`
   Note the **Template ID**.
3. Note the account's **Public Key**.

`{{summary}}` is the whole enquiry as text, laid out in sections. These values are also sent, in case you want them separately in the template: `company`, `from_name`, `reply_to`, `phone`, `country`, `product`, `message`.

## 2. Captcha (Google reCAPTCHA v2)

EmailJS supports reCAPTCHA version 2 only.

1. In the Google reCAPTCHA admin console, register the site for reCAPTCHA v2, "I am not a robot" checkbox. Add every address the site is served from (for example `kaysonstechno.com`, `www.kaysonstechno.com` and the `github.io` address if it is used).
2. Google gives two keys. The **site key** goes in `site-config.js`. The **secret key** goes in EmailJS: open the template, Settings tab, enable reCAPTCHA V2 verification and paste the secret key there. Never put the secret key in the website files.

Once this is enabled in EmailJS, the template cannot be used without a solved captcha.

## 3. site-config.js

```js
emailjs:   { publicKey: "…", serviceId: "…", templateId: "…" },
recaptcha: { siteKey: "…" },
```

Publish, then send a test enquiry from the live site and check that it arrives and that Reply answers the visitor.

Notes:
- If sending fails, or the captcha cannot load, the visitor keeps everything they typed and is offered the prepared email instead.
- EmailJS plans limit the number of emails per month; check the limit of your plan against the enquiries you expect.
- The captcha loads from Google only when the visitor reaches the last step of the form. The privacy policy on `legal.html` mentions EmailJS and reCAPTCHA.

## Analytics (optional)

Enter the GA4 measurement ID (`G-…`) under `analytics.measurementId`. Analytics loads only after the visitor allows it; the footer then shows a link to change the choice. A sent enquiry is recorded as `generate_lead`; no names, addresses or message text are passed to analytics.

The sitemap is `sitemap.xml`. Submit it in Search Console for the final domain.
