# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a minimal fantasy ball project that appears to be in its initial setup phase. The repository currently contains only OAuth2 configuration for what seems to be a Yahoo Fantasy Sports integration.

## Current Structure

- `oauth2.json` - Contains OAuth2 credentials for Yahoo Fantasy Sports API integration
  - Uses Yahoo's OAuth2 consumer key/secret
  - Configured for localhost:8080 redirect URI
  - Bearer token type authentication

## Development Notes

This appears to be a new project focused on fantasy sports functionality, likely integrating with Yahoo Fantasy Sports APIs. The OAuth2 configuration suggests the project will authenticate with Yahoo's services to access fantasy league data.

Since this is an early-stage project with minimal code, standard development practices should be established as the codebase grows.

## Security Considerations

The `oauth2.json` file contains sensitive OAuth2 credentials. Ensure these are properly secured and not committed to version control in production environments.