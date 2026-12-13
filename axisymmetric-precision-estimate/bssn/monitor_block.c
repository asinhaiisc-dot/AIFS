    // ---- added by hand (not nrpy-generated): lapse / trK monitor to 17 digits, and abort on non-finite data ----
    for (int grid = 0; grid < commondata->NUMGRIDS; grid++) {
      const int Nxx_plus_2NGHOSTS0 = griddata[grid].params.Nxx_plus_2NGHOSTS0;
      const int Nxx_plus_2NGHOSTS1 = griddata[grid].params.Nxx_plus_2NGHOSTS1;
      const int Nxx_plus_2NGHOSTS2 = griddata[grid].params.Nxx_plus_2NGHOSTS2;
      const REAL *restrict yy = griddata[grid].gridfuncs.y_n_gfs;
      REAL amin = 1e300, amax = -1e300, Kmax = 0.0, cfmin = 1e300;
      long nbad = 0;
      for (int k = NGHOSTS; k < Nxx_plus_2NGHOSTS2 - NGHOSTS; k++)
        for (int j = NGHOSTS; j < Nxx_plus_2NGHOSTS1 - NGHOSTS; j++)
          for (int i = NGHOSTS; i < Nxx_plus_2NGHOSTS0 - NGHOSTS; i++) {
            const REAL a = yy[IDX4(ALPHAGF, i, j, k)], K = yy[IDX4(TRKGF, i, j, k)], c = yy[IDX4(CFGF, i, j, k)];
            if (!isfinite(a) || !isfinite(K) || !isfinite(c)) { nbad++; continue; }
            if (a < amin) amin = a;
            if (a > amax) amax = a;
            if (fabs(K) > Kmax) Kmax = fabs(K);
            if (c < cfmin) cfmin = c;
          }
      const REAL a0 = yy[IDX4(ALPHAGF, NGHOSTS, Nxx_plus_2NGHOSTS1 / 2, NGHOSTS)];
      FILE *fmon = fopen("lapse_monitor.txt", "a");
      fprintf(fmon, "%.6f %.17e %.17e %.17e %.17e %.17e %ld\n", (double)currtime, (double)a0, (double)amin, (double)amax, (double)Kmax, (double)cfmin, nbad);
      fclose(fmon);
      if (nbad > 0) {
        fprintf(stderr, "\nlapse monitor: %ld non-finite points at t=%g; aborting\n", nbad, (double)currtime);
        exit(3);
      }
    }
    // ---- end of hand-added block ----
