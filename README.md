# Sapienza Lab website

Static migration of the public sapienzalab.org website for GitHub Pages. The original page addresses are preserved. The approved selected publications, linked PhD thesis catalogue and recent outreach additions are included; see the migration report for remaining historical content issues.

The site needs Python 3.9 or newer to build. It has no package dependencies and no Squarespace runtime.

## Current deployment

- Website: [sapienzalab.org](https://sapienzalab.org/)
- Repository: [r1cc4rd0/r1cc4rd0.github.io](https://github.com/r1cc4rd0/r1cc4rd0.github.io)
- GitHub Actions builds, checks and deploys pushes to `main`.
- The custom domain is `sapienzalab.org`; the apex A records and `www` CNAME point to GitHub Pages. Confirm HTTPS before ending the previous hosting subscription.

## Preview locally

Run these commands from this directory:

```sh
python3 scripts/build.py
python3 scripts/check.py
python3 -m http.server 8765 --directory dist
```

Open <http://localhost:8765>. Stop the server with Ctrl+C.

For a project site hosted under a repository path:

```sh
python3 scripts/build.py --base-path /sapienzalab --site-url https://YOUR-ACCOUNT.github.io
```

The GitHub workflow reads the appropriate path and domain from Pages settings automatically.

## Update content

- Edit page text and links in `content/pages/*.html`.
- Edit page titles and banner information in `content/site.json`.
- Add images to `assets/media/` and use their local `/assets/media/...` paths.
- Change common layout in `templates/page.html`, styling in `assets/css/site.css`, and navigation behavior in `assets/js/site.js`.

Run the build to check changes locally. Committing to `main` rebuilds and publishes the site once GitHub Pages is enabled. `dist/` is generated; edit the source files instead.

## Publish a preview on GitHub Pages

1. Create a repository in the intended GitHub account or lab organization. A public repository supports GitHub Free. Name it `ACCOUNT.github.io` for an account root site, or use another name for a project site.
2. Push all source files, including `.github/workflows/pages.yml`, to its `main` branch.
3. In repository **Settings → Pages**, choose **GitHub Actions** as the source. Leave the custom domain empty during preview.
4. Run **Publish lab website** from the **Actions** tab if a new run does not start automatically.
5. Wait for both build and deployment to succeed, then open the URL shown by the deployment. Review the desktop and mobile layouts, page navigation, images, videos, map, publication links, and downloads.

The repository and GitHub Pages deployment are active at the URLs above. The apex custom domain is configured in GitHub Pages settings.

## Custom domain and DNS

Keep the current hosting active until the new site works and the domain switch has been checked.

1. Record the current DNS records and confirm where the domain is registered and where its DNS is managed. Changing hosting does not require transferring the domain registration.
2. Verify ownership of `sapienzalab.org` in the intended GitHub account or organization.
3. Set `sapienzalab.org` as the repository's custom domain **before** changing DNS.
4. At the DNS provider, point the `www` CNAME to `r1cc4rd0.github.io` without the repository name. Configure the apex `sapienzalab.org` using GitHub's documented A records or an appropriate ALIAS/ANAME. Configure both names so GitHub can redirect `www` to the apex domain.
5. Preserve all email-related **MX**, **SPF**, **DKIM**, and **DMARC** records and any unrelated subdomains. Do not replace the domain's whole DNS zone or nameservers merely to change web hosting.
6. Wait for DNS and certificate provisioning, then enable **Enforce HTTPS** in Pages. DNS changes may take up to 24 hours.
7. Confirm both domain names, old page addresses, email delivery if applicable, images, videos, and downloads. Re-run the workflow after configuring the custom domain so canonical URLs and the sitemap use the final host.
8. Retain a source backup and the previous DNS values. End the old hosting subscription only after confirming everything required has migrated, including any separately hosted files or services.

The Actions deployment does not require a `CNAME` file; `sapienzalab.org` is configured in repository Pages settings. The build defaults to this apex origin, and the workflow reads the origin from Pages settings.

Official guidance: [GitHub Pages custom workflows](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages), [custom domains](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site), and [domain verification](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/verifying-your-custom-domain-for-github-pages).
